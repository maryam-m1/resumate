class AppError(Exception):
    status_code = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404


class EmptyPdfError(AppError):
    status_code = 422


class NoSkillsError(AppError):
    status_code = 422


class StructuredOutputError(AppError):
    status_code = 502


class ServiceUnavailableError(AppError):
    status_code = 503
