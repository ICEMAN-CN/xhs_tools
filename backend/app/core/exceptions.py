"""自定义异常类"""


class XHSError(Exception):
    """XHS Tools 基础异常类"""

    def __init__(self, message: str, code: int = 1):
        self.message = message
        self.code = code
        super().__init__(self.message)


class NoteNotFoundError(XHSError):
    """笔记不存在"""

    def __init__(self, note_id: str):
        super().__init__(f"笔记不存在: {note_id}", code=404)


class NoteAlreadyExistsError(XHSError):
    """笔记已存在"""

    def __init__(self, note_id: str):
        super().__init__(f"笔记已存在: {note_id}", code=409)


class ValidationError(XHSError):
    """数据验证错误"""

    def __init__(self, message: str):
        super().__init__(message, code=400)


class CrawlerError(XHSError):
    """爬虫错误"""

    def __init__(self, message: str):
        super().__init__(message, code=500)


class AIServiceError(XHSError):
    """AI 服务错误"""

    def __init__(self, message: str = "AI 服务不可用"):
        super().__init__(message, code=503)


class AuthenticationError(XHSError):
    """认证错误"""

    def __init__(self, message: str = "认证失败"):
        super().__init__(message, code=401)


class RateLimitError(XHSError):
    """请求频率限制"""

    def __init__(self, message: str = "请求过于频繁，请稍后重试"):
        super().__init__(message, code=429)
