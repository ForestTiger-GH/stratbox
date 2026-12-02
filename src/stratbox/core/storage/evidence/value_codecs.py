"""Finite trusted payload codecs supplied by the selected catalog.

Artifact bytes identify a declared codec; they never select a module, callable
or Python constructor. The enclosing journal freezes this runtime vocabulary.
Only codecs actually used by payloads become durable recovery requirements.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.shared.data.codecs.schema import semantic_type_id
from stratbox.shared.data.datasets.models import DerivedDataset, IntegratedDataset, SourceDataset
from stratbox.shared.data.products import View
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class BoundPayloadCodec:
    codec_id: str
    schema: int
    identity: str
    native_type_ids: tuple[str, ...]
    encoder: Callable
    decoder: Callable

    def __post_init__(self):
        if (not isinstance(self.codec_id,str) or not 1<=len(self.codec_id)<=256
                or type(self.schema) is not int or self.schema<1
                or not isinstance(self.identity,str) or len(self.identity)!=64
                or not isinstance(self.native_type_ids,tuple) or not 1<=len(self.native_type_ids)<=256
                or len(set(self.native_type_ids))!=len(self.native_type_ids)
                or any(not isinstance(item,str) or not 1<=len(item)<=512 for item in self.native_type_ids)
                or not callable(self.encoder) or not callable(self.decoder)):
            raise StratboxValueError('evidence.payload_codec_invalid')

    @property
    def descriptor(self):
        return {'codec_id':self.codec_id,'schema':self.schema,'identity':self.identity}


@dataclass(frozen=True,slots=True,init=False)
class PayloadCodecs:
    """Immutable installed callbacks; codec IDs cannot be replaced in place."""
    definitions:tuple[BoundPayloadCodec,...]
    by_id:Mapping
    by_type:Mapping
    def __init__(self, definitions=()):
        if isinstance(definitions,PayloadCodecs):
            definitions=definitions.definitions
        definitions=tuple(definitions)
        if len(definitions)>256 or any(not isinstance(item,BoundPayloadCodec) for item in definitions):
            raise StratboxValueError('evidence.payload_codec_invalid')
        by_id,by_type={},{}
        for definition in definitions:
            if definition.codec_id in by_id or any(item in by_type for item in definition.native_type_ids):
                raise StratboxValueError('evidence.payload_codec_conflict')
            by_id[definition.codec_id]=definition
            by_type.update((item,definition) for item in definition.native_type_ids)
        object.__setattr__(self,'definitions',tuple(by_id[key] for key in sorted(by_id)))
        object.__setattr__(self,'by_id',MappingProxyType(by_id))
        object.__setattr__(self,'by_type',MappingProxyType(by_type))

    @property
    def descriptors(self):
        return tuple(item.descriptor for item in self.definitions)

    def select(self,value):
        content=value.value if isinstance(value,View) else value
        native=content.native if isinstance(content,(SourceDataset,IntegratedDataset,DerivedDataset)) else content
        return self.by_type.get(semantic_type_id(type(native)))

    def resolve(self,descriptor):
        if (not isinstance(descriptor,Mapping) or set(descriptor)!={'codec_id','schema','identity'}
                or not isinstance(descriptor['codec_id'],str)):
            raise StratboxValueError('evidence.payload_codec_invalid')
        selected=self.by_id.get(descriptor['codec_id'])
        if selected is None:
            raise StratboxValueError('evidence.payload_codec_unavailable')
        if selected.descriptor!=descriptor:
            raise StratboxValueError('evidence.payload_codec_conflict')
        return selected

    def validate_requirements(self,requirements):
        if (not isinstance(requirements,(list,tuple)) or len(requirements)>256
                or any(not isinstance(item,Mapping) for item in requirements)):
            raise StratboxValueError('evidence.payload_codec_invalid')
        identifiers=[]
        for item in requirements:
            identifiers.append(self.resolve(item).codec_id)
        if identifiers!=sorted(set(identifiers)):
            raise StratboxValueError('evidence.payload_codec_invalid')
        return tuple(dict(item) for item in requirements)


EMPTY_PAYLOAD_CODECS=PayloadCodecs()


def read_payload_codec_requirements(directory,codecs):
    """Admit the durable schema guard using reads only, before owner writes."""
    path=directory/'payload-codecs.json'
    if directory.is_symlink() or path.is_symlink():
        raise StratboxValueError('evidence.payload_codec_invalid')
    if not path.exists():
        return ()
    if path.stat().st_size>128*1024:
        raise StratboxValueError('evidence.payload_codec_invalid')
    import json
    try:
        document=json.loads(path.read_bytes())
    except (ValueError,UnicodeError) as error:
        raise StratboxValueError('evidence.payload_codec_invalid') from error
    if (not isinstance(document,dict) or set(document)!={'schema','codecs'}
            or document['schema']!='stratbox.payload-codecs/1'):
        raise StratboxValueError('evidence.payload_codec_invalid')
    return codecs.validate_requirements(document['codecs'])
