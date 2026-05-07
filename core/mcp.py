from django.shortcuts import render
from django.db.models import Q

# Create your views here.

from typing import List, Optional, Any

from core.models import *

from mcp_server import ModelQueryToolset
from mcp_server import MCPToolset


#class ShipOperator(models.Model):
#class ShipMeasure(models.Model):
#class FeatureType(models.Model):
#class ShipFeature(models.Model):
#class ShipModelFeature(models.Model):
#class ShipModelMeasure(models.Model):
#class ImageType(models.Model):
#class Image(models.Model):
#class ModelImage(models.Model):
#class ShipImage(models.Model):
#class Ship(models.Model):
#class ShipAttested(models.Model):
#class LinkSource(models.Model):
#class ShipReference(models.Model):
#class ShipModelReference(models.Model):
#class ShipInstanceFeature(models.Model):
#class ShipInstanceMeasure(models.Model):
#class Fleet(models.Model):
#class Classification(models.Model):
#class PersonalTrait(models.Model):
#class Species(models.Model):
#class SpeciesReference(models.Model):
#class SpeciesTrait(models.Model):
#class SpeciesClassification(models.Model):
#class ShipProfile(models.Model):
#class ShipProfileMeasure(models.Model):
#class Character(models.Model):
#class CharacterReference(models.Model):
#class CharacterSpecies(models.Model):
#class CharacterStat(models.Model):
#class EventType(models.Model):
#class CharacterTrait(models.Model):
#class DeckDescriptor(models.Model):
#class ShipModelDeck(models.Model):
#class ShipDeck(models.Model):
#class CharacterEvent(models.Model):

#class CharacterEventReference(models.Model):
class EraReferenceTool(ModelQueryToolset):
    model=EraReference
class ShipEraTool(ModelQueryToolset):
    model = Era

class ShipOperatorTool(ModelQueryToolset):
    model = ShipOperator

class ShipModelTool(ModelQueryToolset):
    model = ShipModel

    
class ShipTool(ModelQueryToolset):
    model = Ship

    
class ShipDeckTool(ModelQueryToolset):
    model = ShipDeck    

class DeckDescriptorTool(ModelQueryToolset):
    model = DeckDescriptor    

class ShipModelDeckTool(ModelQueryToolset):
    model = ShipModelDeck    

class ShipProfileTool(ModelQueryToolset):
    model = ShipProfile

class ShipBuildingFacilityTool(ModelQueryToolset):
    model = ShipBuildingFacility

class ShipProfileMeasureTool(ModelQueryToolset):
    model = ShipProfileMeasure


#class FleetCommand(MCPToolset):
#    def get_ships(self, model=None, canon=None, stardate=None, q=None) -> list[Ship]: 
#        ret = Ship.objects.all()
#        if canon:
#            ret = ret.filter(canon__icontains=canon)
#        if q: 
#            ret = ret.filter(name__icontains=q)
#        return list(ret)
#
#    def get_ship(self, id, canon=None, stardate=None) -> Ship: 
#        ret = Ship.objects.get(id=id)
#        return ret