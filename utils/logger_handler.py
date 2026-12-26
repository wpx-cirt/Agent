import logging                                            # 导入Python标准日志模块
from utils.path_tool import get_abs_path                        # 导入项目自定义的路径工具函数，用于获取绝对路径
import os                                                 # 导入os模块，用于文件和目录操作
from datetime import datetime                             # 导入datetime，用于生成带有日期的日志文件名

# 日志保存的根目录
LOG_ROOT = get_abs_path("logs")                           # 通过get_abs_path获取"logs"目录的绝对路径，作为所有日志文件的根目录

# 确保日志的目录存在
os.makedirs(LOG_ROOT, exist_ok=True)                      # 如果LOG_ROOT目录不存在则创建它，exist_ok=True表示目录已存在时不抛出异常

# 日志的格式配置  error info debug
DEFAULT_LOG_FORMAT = logging.Formatter(                   # 创建一个日志格式化器，定义日志输出的统一格式
    '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
)                                                         # 格式依次为：时间 - 日志器名称 - 日志级别 - 文件名:行号 - 日志消息


def get_logger(                                           # 定义获取日志器的工厂函数
        name: str = "agent1",                             # 日志器名称，默认为"agent1"，用于区分不同的日志器实例
        console_level: int = logging.INFO,                # 控制台输出的最低日志级别，默认INFO（只显示INFO及以上级别）
        file_level: int = logging.DEBUG,                  # 文件输出的最低日志级别，默认DEBUG（记录所有级别日志）
        log_file = None,                                  # 日志文件路径，默认为None，将在函数内部自动生成
) -> logging.Logger:                                      # 返回一个配置好的logging.Logger对象
    logger = logging.getLogger(name)                      # 通过名称获取或创建一个Logger实例
    logger.setLevel(logging.DEBUG)                        # 将Logger的整体级别设为DEBUG，确保所有级别都能被捕获（具体过滤由各Handler控制）

    # 避免重复添加Handler
    if logger.handlers:                                   # 检查当前Logger是否已有Handler（避免重复调用时添加多个处理器）
        return logger                                     # 如果已有Handler，直接返回该Logger，不再重复配置

    # 控制台Handler
    console_handler = logging.StreamHandler()             # 创建控制台输出Handler，将日志输出到标准输出流（终端）
    console_handler.setLevel(console_level)               # 设置控制台Handler的日志级别，低于此级别的日志不会在控制台显示
    console_handler.setFormatter(DEFAULT_LOG_FORMAT)     # 为控制台Handler设置统一的日志格式

    logger.addHandler(console_handler)                    # 将控制台Handler添加到Logger中

    # 文件Handler
    if not log_file:                                      # 如果未指定日志文件路径，则自动生成
        log_file = os.path.join(LOG_ROOT, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")
                                                          # 生成日志文件路径：日志根目录/日志器名称_当前日期.log，例如 agent1_20260623.log

    file_handler = logging.FileHandler(log_file, encoding='utf-8')
                                                          # 创建文件输出Handler，将日志写入指定文件，使用UTF-8编码以支持中文
    file_handler.setLevel(file_level)                     # 设置文件Handler的日志级别，低于此级别的日志不会写入文件
    file_handler.setFormatter(DEFAULT_LOG_FORMAT)        # 为文件Handler设置统一的日志格式

    logger.addHandler(file_handler)                       # 将文件Handler添加到Logger中

    return logger                                         # 返回配置完成的Logger对象


# 快捷获取日志器
logger = get_logger()                                     # 使用默认参数获取一个预配置的Logger实例，方便其他模块直接导入使用


if __name__ == '__main__':                                # 如果当前文件作为主程序运行（而非被导入）
    logger.info("信息日志")                                # 测试：输出一条INFO级别的日志
    logger.error("错误日志")                               # 测试：输出一条ERROR级别的日志
    logger.warning("警告日志")                             # 测试：输出一条WARNING级别的日志
    logger.debug("调试日志")                               # 测试：输出一条DEBUG级别的日志