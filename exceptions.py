"""Custom exceptions used across the Code Complexity Analyzer."""


class AnalyzerError(Exception):
    """Base class for all project-specific exceptions."""


class InvalidGitHubURLError(AnalyzerError):
    """Raised when a GitHub URL is malformed or unsupported."""


class GitHubFetchError(AnalyzerError):
    """Raised when remote Python source cannot be fetched from GitHub."""


class FileReadError(AnalyzerError):
    """Raised when a local file cannot be read safely."""


class UnsupportedFileTypeError(AnalyzerError):
    """Raised when an input file is not a Python file."""


class EmptyInputError(AnalyzerError):
    """Raised when no analyzable source code is provided."""


class AnalysisExecutionError(AnalyzerError):
    """Raised when static analysis fails due to invalid source."""


class ReportWriteError(AnalyzerError):
    """Raised when the report cannot be written to disk."""
