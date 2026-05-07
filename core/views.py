from django.shortcuts import render
from django.db.models import Q

# Create your views here.

from typing import List, Optional, Any

from core.models import *

from ninja import NinjaAPI, ModelSchema
from ninja.pagination import paginate

api = NinjaAPI()

class ShipMeasureSchema(ModelSchema):
    class Meta:
        model = ShipMeasure
        fields ="__all__"

class ShipInstanceMeasureSchema(ModelSchema):
    measure: ShipMeasureSchema
    class Meta:
        model = ShipInstanceMeasure
        fields ="__all__"

class ShipModelMeasureSchema(ModelSchema):
    measure: ShipMeasureSchema
    class Meta:
        model = ShipModelMeasure
        fields ="__all__"

class ShipProfileSchema(ModelSchema):
    class Meta:
        model = ShipProfile
        fields ="__all__"


class ShipFeatureSchema(ModelSchema):
    class Meta:
        model = ShipFeature
        fields ="__all__"

class ImageSchema(ModelSchema):
    class Meta:
        model = Image
        fields ="__all__"

class ModelImageSchema(ModelSchema):
    image: ImageSchema
    class Meta:
        model = ModelImage
        fields ="__all__"
class ShipImageSchema(ModelSchema):
    image: ImageSchema
    class Meta:
        model = ShipImage
        fields ="__all__"



class ShipOperatorSchema(ModelSchema):
    class Meta:
        model = ShipOperator
        fields ="__all__"
        
class CompactModelSchema(ModelSchema):
    operator: ShipOperatorSchema
    class Meta:
        model = ShipModel
        fields ='id,operator,name'.split(',')

class CompactShipSchema(ModelSchema):
    operator: Optional[str]
    class Meta:
        model = Ship
        fields ='id,model,canon,callsign,name'.split(',')
        
    @staticmethod
    def resolve_operator(obj):
        try:
            return obj.model.operator.name
        except:
            return None

       
class CompacterShipSchema(ModelSchema):
    class Meta:
        model = Ship
        fields ='id,model,canon,callsign,name'.split(',')


class ShipModelReferenceSchema(ModelSchema):
    class Meta:
        model = ShipModelReference
        fields ="__all__"

class ShipModelSchema(ModelSchema):
    references: List[ShipModelReferenceSchema]
    measures: List[ShipModelMeasureSchema]
    ships: List[CompacterShipSchema]
    operator: ShipOperatorSchema
    sublcass_of: Optional[CompactModelSchema] = None
    class Meta:
        model = ShipModel
        fields ="__all__"


class ShipReferenceSchema(ModelSchema):
    class Meta:
        model = ShipReference
        fields ="__all__"
class ShipAttestedSchema(ModelSchema):
    class Meta:
        model = ShipAttested
        fields ="__all__"

class ShipSchema(ModelSchema):
    name: Optional[str]
    model: Optional[CompactModelSchema]
    measures: List[ShipInstanceMeasureSchema]
    references: List[ShipReferenceSchema]
    attested: List[ShipAttestedSchema]
    images: List[ShipImageSchema]
    class Meta:
        model = Ship
        fields ="__all__"

    @staticmethod
    def resolve_measures(obj):
        r= obj.measures.all().values_list('measure__key', flat=True)
        return obj.measures.all().union(obj.model.measures.exclude(measure__key__in=r))


_SHIP_MODEL_PREFETCH = (
    "measures__measure",
    "references__source",
    "ships",
)
_SHIP_PREFETCH = (
    "measures__measure",
    "model__measures__measure",
    "references__source",
    "attested",
    "images__image",
)


@api.get('/operators', response=List[ShipOperatorSchema])
def get_operators(request, canon=None, stardate=None, q=None):
    return ShipOperator.objects.all()


@api.get('/models', response=List[ShipModelSchema])
@paginate
def get_ship_models(request, canon=None, stardate=None, q=None):
    ret = (ShipModel.objects
           .select_related("operator", "subclass_of__operator")
           .prefetch_related(*_SHIP_MODEL_PREFETCH))
    if q:
        ret = ret.filter(name__icontains=q)
    return ret

@api.get('/models/{id}', response=ShipModelSchema)
def get_ship_model(request, id, canon=None, stardate=None):
    return (ShipModel.objects
            .select_related("operator", "subclass_of__operator")
            .prefetch_related(*_SHIP_MODEL_PREFETCH)
            .get(id=id))


@api.get('/ships', response=List[CompactShipSchema])
@paginate
def get_ships(request, model=None, canon=None, stardate=None, q=None):
    ret = Ship.objects.select_related("model__operator")
    if canon:
        ret = ret.filter(canon__icontains=canon)
    if q:
        ret = ret.filter(Q(name__icontains=q)|Q(callsign__icontains=q))
    return ret


@api.get('/ships/{id}', response=ShipSchema)
def get_ship(request, id, canon=None, stardate=None):
    return (Ship.objects
            .select_related("model__operator")
            .prefetch_related(*_SHIP_PREFETCH)
            .get(id=id))
