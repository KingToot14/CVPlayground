from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable
from typing import ClassVar as _ClassVar, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class Empty(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SimpleMessage(_message.Message):
    __slots__ = ("message",)
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    message: str
    def __init__(self, message: _Optional[str] = ...) -> None: ...

class Status(_message.Message):
    __slots__ = ("success", "message")
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    success: bool
    message: str
    def __init__(self, success: bool = ..., message: _Optional[str] = ...) -> None: ...

class PIDStatus(_message.Message):
    __slots__ = ("success", "pid")
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    PID_FIELD_NUMBER: _ClassVar[int]
    success: bool
    pid: int
    def __init__(self, success: bool = ..., pid: _Optional[int] = ...) -> None: ...

class TerminateParams(_message.Message):
    __slots__ = ("forceTerminate",)
    FORCETERMINATE_FIELD_NUMBER: _ClassVar[int]
    forceTerminate: bool
    def __init__(self, forceTerminate: bool = ...) -> None: ...

class Landmark(_message.Message):
    __slots__ = ("numHands", "landmarks")
    NUMHANDS_FIELD_NUMBER: _ClassVar[int]
    LANDMARKS_FIELD_NUMBER: _ClassVar[int]
    numHands: int
    landmarks: _containers.RepeatedScalarFieldContainer[float]
    def __init__(self, numHands: _Optional[int] = ..., landmarks: _Optional[_Iterable[float]] = ...) -> None: ...
