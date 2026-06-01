import os
import re
import ast
import time
from typing import List, Dict, Any, Optional, Tuple
from src.core.llm_provider import LLMProvider
from src.telemetry.logger import logger
from src.telemetry.metrics import tracker

class ReActAgent:
    """
    SKELETON: A ReAct-style Agent that follows the Thought-Action-Observation loop.
    Students should implement the core loop logic and tool execution.
    """
    
    def __init__(self, llm: LLMProvider, tools: List[Dict[str, Any]], max_steps: int = 5):
        self.llm = llm
        self.tools = tools
        self.max_steps = max_steps
        self.history = []

    def get_system_prompt(self) -> str:
        """
        TODO: Implement the system prompt that instructs the agent to follow ReAct.
        Should include:
        1.  Available tools and their descriptions.
        2.  Format instructions: Thought, Action, Observation.
        """
        tool_descriptions = "\n".join(
            [
                f"- {tool['name']}({self._format_parameters(tool)}): {tool['description']}"
                for tool in self.tools
            ]
        )
        return f"""
You are a ReAct rental-booking agent. Your advantage over a normal chatbot is that
you can inspect real tool results before answering. Do not invent rental data,
prices, fees, ratings, or arithmetic results.

Available tools:
{tool_descriptions}

Use this exact loop:
Thought: brief reason for the next step
Action: tool_name(arg_name=value, arg_name=value)
Observation: the application will add this after executing your action

Repeat Thought/Action/Observation until you have enough evidence, then write:
Final Answer: concise answer grounded in the observations

Rules:
- Use only the listed tool names.
- Provide all required arguments by name.
- If a tool returns no matches or an error, explain the limitation in Final Answer.
- Never write Observation yourself.
""".strip()

    def run(self, user_input: str) -> str:
        """
        TODO: Implement the ReAct loop logic.
        1. Generate Thought + Action.
        2. Parse Action and execute Tool.
        3. Append Observation to prompt and repeat until Final Answer.
        """
        logger.log_event("AGENT_START", {"input": user_input, "model": self.llm.model_name})
        
        started_at = time.time()
        scratchpad = f"User question: {user_input}\n"
        steps = 0
        last_response = ""

        while steps < self.max_steps:
            result = self.llm.generate(scratchpad, system_prompt=self.get_system_prompt())
            last_response = result.get("content", "").strip()
            usage = result.get("usage", {}) or {}

            tracker.track_request(
                provider=result.get("provider", "unknown"),
                model=self.llm.model_name,
                usage=usage,
                latency_ms=result.get("latency_ms", 0),
            )

            logger.log_event(
                "AGENT_STEP",
                {
                    "step": steps + 1,
                    "response": last_response,
                    "usage": usage,
                    "latency_ms": result.get("latency_ms", 0),
                },
            )

            final_answer = self._parse_final_answer(last_response)
            if final_answer:
                total_latency_ms = int((time.time() - started_at) * 1000)
                logger.log_event(
                    "AGENT_END",
                    {
                        "steps": steps + 1,
                        "status": "final_answer",
                        "total_latency_ms": total_latency_ms,
                    },
                )
                return final_answer

            action = self._parse_action(last_response)
            if action:
                tool_name, args = action
                observation = self._execute_tool(tool_name, args)
                scratchpad += (
                    f"\n{last_response}\n"
                    f"Observation: {observation}\n"
                )
            else:
                logger.log_event(
                    "AGENT_ERROR",
                    {
                        "step": steps + 1,
                        "error_code": "PARSER_ERROR",
                        "response": last_response,
                    },
                )
                scratchpad += (
                    f"\n{last_response}\n"
                    "Observation: Parser error. Use exactly "
                    "Action: tool_name(arg_name=value, arg_name=value) "
                    "or Final Answer: ...\n"
                )

            steps += 1
            
        logger.log_event(
            "AGENT_END",
            {
                "steps": steps,
                "status": "timeout",
                "error_code": "TIMEOUT",
                "total_latency_ms": int((time.time() - started_at) * 1000),
                "last_response": last_response,
            },
        )
        return (
            "I could not complete the request within the agent step limit. "
            "This is a ReAct limitation to review in the logs as a TIMEOUT."
        )

    def _execute_tool(self, tool_name: str, args: str) -> str:
        """
        Helper method to execute tools by name.
        """
        for tool in self.tools:
            if tool['name'] == tool_name:
                try:
                    parsed_args = self._parse_tool_args(args)
                    logger.log_event(
                        "TOOL_CALL",
                        {"tool": tool_name, "arguments": parsed_args},
                    )
                    result = tool["function"](**parsed_args)
                    logger.log_event(
                        "TOOL_RESULT",
                        {"tool": tool_name, "result": result},
                    )
                    return str(result)
                except TypeError as exc:
                    message = f"Tool argument error for {tool_name}: {exc}"
                    logger.log_event(
                        "AGENT_ERROR",
                        {
                            "error_code": "TOOL_ARGUMENT_ERROR",
                            "tool": tool_name,
                            "raw_args": args,
                            "message": message,
                        },
                    )
                    return message
                except Exception as exc:
                    message = f"Tool execution error for {tool_name}: {exc}"
                    logger.log_event(
                        "AGENT_ERROR",
                        {
                            "error_code": "TOOL_EXECUTION_ERROR",
                            "tool": tool_name,
                            "raw_args": args,
                            "message": message,
                        },
                    )
                    return message
        logger.log_event(
            "AGENT_ERROR",
            {"error_code": "HALLUCINATION_ERROR", "tool": tool_name},
        )
        return f"Tool {tool_name} not found."

    def _parse_final_answer(self, text: str) -> Optional[str]:
        match = re.search(r"Final Answer\s*:\s*(.*)", text, re.IGNORECASE | re.DOTALL)
        if not match:
            return None
        return match.group(1).strip()

    def _parse_action(self, text: str) -> Optional[Tuple[str, str]]:
        match = re.search(
            r"Action\s*:\s*([a-zA-Z_][\w]*)\s*\((.*?)\)",
            text,
            re.IGNORECASE | re.DOTALL,
        )
        if not match:
            return None
        return match.group(1), match.group(2).strip()

    def _parse_tool_args(self, args: str) -> Dict[str, Any]:
        if not args:
            return {}

        call_ast = ast.parse(f"tool({args})", mode="eval").body
        if not isinstance(call_ast, ast.Call):
            raise ValueError("Action arguments must be a function-call argument list.")

        parsed_args: Dict[str, Any] = {}
        for keyword in call_ast.keywords:
            if keyword.arg is None:
                raise ValueError("Use named arguments only; **kwargs is not supported.")
            parsed_args[keyword.arg] = ast.literal_eval(keyword.value)

        if call_ast.args:
            raise ValueError("Use named arguments only, for example city='Berlin'.")

        return parsed_args

    def _format_parameters(self, tool: Dict[str, Any]) -> str:
        parameters = tool.get("parameters", {})
        if not parameters:
            return ""
        return ", ".join(parameters.keys())
