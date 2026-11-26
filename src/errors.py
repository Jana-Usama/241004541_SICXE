class AssemblerError(Exception):
    """Raised when the assembler finds a problem in the source program."""

    def __init__(self, message, line_number=None):
        self.message = message
        self.line_number = line_number
        super().__init__(message)

    def __str__(self):
        if self.line_number is not None:
            return f"Error at line {self.line_number}: {self.message}"
        return f"Error: {self.message}"