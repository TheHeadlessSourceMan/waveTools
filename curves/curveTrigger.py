"""
A callback that can be triggered when something happens with a curve.

This is smart enough to understand whether you want to get the
time, value, or curve, or any combination of those when the trigger happens.
"""
import inspect
import typing
from .curveBase import CurveBase,CurveTimeValue,CurveValueT


TimeValueOrCurve=typing.Union[
    CurveTimeValue,CurveValueT,CurveBase[CurveValueT]]
CurveTriggerFunction=typing.Union[
    typing.Callable[[],None],
    typing.Callable[[
        TimeValueOrCurve[CurveValueT]],None],
    typing.Callable[[
        TimeValueOrCurve[CurveValueT],
        TimeValueOrCurve[CurveValueT]],None],
    typing.Callable[[
        TimeValueOrCurve[CurveValueT],
        TimeValueOrCurve[CurveValueT],
        TimeValueOrCurve[CurveValueT]],None]
    ]


def callTriggerFunction(
    triggerFunction:typing.Optional[CurveTriggerFunction[CurveValueT]],
    time:CurveTimeValue,
    value:CurveValueT,
    curve:CurveBase[CurveValueT]):
    """
    Call the trigger function with the appropriate arguments based on
    the typing types in its signature.
    """
    if triggerFunction is None:
        return
    sig=inspect.signature(triggerFunction)
    hints=typing.get_type_hints(triggerFunction)
    candidates:typing.List[typing.Tuple[str,typing.Any]]=[
        ("time",time),("value",value),("curve",curve)]
    used:set[str]=set()
    resolvedArgs:list[typing.Any]=[]
    def _annotationMatchesKind(
        annotation:typing.Any,
        kind:str,
        obj:typing.Any
        )->bool:
        """
        Check if the given annotation matches the expected kind
        ("time", "value", or "curve") for the provided object.
        """
        if annotation is inspect._empty or annotation is typing.Any:
            return False
        origin=typing.get_origin(annotation)
        if origin in (typing.Union,types.UnionType):
            return any(_annotationMatchesKind(a,kind,obj) for a in typing.get_args(annotation))
        if isinstance(annotation,typing.TypeVar):
            return kind=="value" and annotation is CurveValueT
        if kind=="time":
            return annotation is CurveTimeValue
        if kind=="curve":
            base=origin or annotation
            try:
                return isinstance(base,type) and issubclass(base,CurveBase)
            except TypeError:
                return False
        # kind == "value"
        if annotation is CurveValueT:
            return True
        base=origin or annotation
        return isinstance(base,type) and isinstance(obj,base)
    params=list(sig.parameters.values())
    positionalIndex=0
    for p in params:
        if p.kind in (inspect.Parameter.VAR_KEYWORD,):
            # no named dispatch here
            continue
        if p.kind==inspect.Parameter.VAR_POSITIONAL:
            for kind,obj in candidates:
                if kind not in used:
                    resolvedArgs.append(obj)
                    used.add(kind)
            continue

        ann=hints.get(p.name,p.annotation)
        chosen=None
        for kind,obj in candidates:
            if kind in used:
                continue
            if _annotationMatchesKind(ann,kind,obj):
                chosen=(kind,obj)
                break
        if chosen is None:
            # fallback when annotation is missing/ambiguous
            while positionalIndex<len(candidates) \
                and candidates[positionalIndex][0] in used:
                positionalIndex+=1
            if positionalIndex>=len(candidates):
                raise TypeError("Trigger function accepts more than 3 positional arguments.") # noqa: E501 # pylint: disable=line-too-long
            chosen=candidates[positionalIndex]
            positionalIndex+=1
        used.add(chosen[0])
        resolvedArgs.append(chosen[1])
    triggerFunction(*resolvedArgs)
