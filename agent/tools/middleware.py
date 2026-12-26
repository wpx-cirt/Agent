from typing import Callable

from langchain.agents import AgentState
from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest
from langchain_core.messages import ToolMessage
from langchain.tools.tool_node import ToolCallRequest
from langgraph.runtime import Runtime

from langgraph.types import Command

from utils.logger_handler import logger
from utils.prompt_loader import load_report_prompts, load_system_prompts


# 工具调用监控
@wrap_tool_call
def monitor_tool(
        #请求的数据封装
        request:ToolCallRequest,
        #执行的函数本身
        handler: Callable[[ToolCallRequest], ToolMessage|Command]
)->ToolMessage|Command:
    logger.info(f"[tool monitor]执行工具:{request.tool_call['name']}")
    logger.info(f"[tool monitor]传入参数:{request.tool_call['args']}")
    try:
        result=handler(request)
        logger.info(f"[tool monitor]工具:{request.tool_call['name']}调用成功")

        if request.tool_call['name']=="fill_context_for_report":
            request.runtime.context["report"]=True

        return result
    except Exception as e:
        logger.error(f"工具{request.tool_call['name']}调用失败,原因:{str(e)}")
        raise e

@before_model
def log_before_model(
        state:AgentState, #整个agent智能体的状态记录
        runtime: Runtime #运行时环境,可以进行终止等等
):
    logger.info(f"[agent monitor]agent执行前,并附带{len(state['messages'])}消息")
    return None

@dynamic_prompt  #每一次在生成提示词之前,都会调用这个函数
def report_prompt_switch(request:ModelRequest): #动态切换提示词
    is_report=request.runtime.context.get("report",False)
    if is_report: #如果当前是生成报告的场景,返回报告生成提示词
        return load_report_prompts()
    return load_system_prompts()