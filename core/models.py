from django.db import models
import uuid
# Create your models here.

def new_uuid():
    return str(uuid.uuid4())

class Era(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    parent = models.ForeignKey('Era', null=True, blank=True, on_delete=models.CASCADE)
    name = models.CharField(max_length=500)
    description = models.TextField(null=True, blank=True)
    start = models.FloatField(db_index=True)
    end = models.FloatField()

    sta = models.BooleanField(default=False)

    def __str__(self):
        ret = self.name
        if self.parent:
            ret += " - " + self.parent.name
        return ret

    class Meta: 
        ordering=["start"]

    


class ShipOperator(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    name = models.CharField(max_length=200)
    organization = models.CharField(max_length=200)
    icon = models.URLField(null=True, blank=True)

    def __str__(self):
        return self.name


class ShipBuildingFacility(models.Model):
    name = models.CharField(max_length=500)
    operator = models.CharField(max_length=500)
    planet = models.CharField(max_length=500)
    system = models.CharField(max_length=200)
    lon = models.FloatField()
    lat = models.FloatField()

    def __str__(self):
        return f"{self.name}, {self.operator} - {self.planet}"

class ShipModel(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    operator = models.ForeignKey(ShipOperator, on_delete=models.PROTECT, default=1)
    name = models.CharField(max_length=200, db_index=True)
    refits = models.ForeignKey('ShipModel', on_delete=models.PROTECT, null=True, blank=True)
    built = models.ManyToManyField(ShipBuildingFacility, blank=True)
    subclass_of = models.ForeignKey('ShipModel', related_name="subclasses", on_delete=models.PROTECT, null=True, blank=True)
    preferred_profiles = models.ManyToManyField('ShipProfile', blank=True)
    auxiliary_vessel = models.BooleanField(default=False)
    era = models.ManyToManyField(Era, blank=True)
    first_ship = models.FloatField(null=True, blank=True)
    last_ship = models.FloatField(null=True, blank=True)

    @property
    def fullname(self):
        ret = ""
        if self.subclass_of:
            ret += self.subclass_of.name + " "
        ret += f"{self.name}"
        if self.auxiliary_vessel:
            ret +=" Shuttle"
        ret +=f" ({self.operator.name})"
        return ret


    def __str__(self):
        return self.fullname

    class Meta: 
        ordering = ["name"]

class ShipMeasure(models.Model):
    key = models.CharField(max_length=200, unique=True)
    label = models.CharField(max_length=200)
    wiki = models.URLField(null=True, blank=True)
    sta = models.BooleanField(default=False)
    unit = models.CharField(max_length=200, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.label

class FeatureType(models.Model):
    label = models.CharField(max_length=200, unique=True)
    wiki = models.URLField(null=True, blank=True)

    def __str__(self):
        return self.label

class ShipFeature(models.Model):
    label = models.CharField(max_length=200, db_index=True)
    wiki = models.URLField(null=True, blank=True)
    feature_type = models.ForeignKey(FeatureType, null=True, blank=True, on_delete=models.PROTECT)
    sta_type = models.CharField(max_length=200, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.label



class ShipModelFeature(models.Model):
    model = models.ForeignKey(ShipModel, on_delete=models.PROTECT)
    feature = models.ForeignKey(ShipFeature, on_delete=models.PROTECT)
    redundancy = models.IntegerField(default=1)
    notes = models.TextField(null=True, blank=True)

class ShipModelMeasure(models.Model):
    model = models.ForeignKey(ShipModel,related_name="measures", on_delete=models.PROTECT)
    measure = models.ForeignKey(ShipMeasure, on_delete=models.PROTECT)
    value = models.CharField(max_length=200)
    source = models.CharField(max_length=200, default="sta")
    notes = models.CharField(max_length=200, null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["model", "measure"], name="ix_modelmeasure_pair")]

class ImageType(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name
class Image(models.Model):
    #model = models.ForeignKey(ShipModel, on_delete=models.PROTECT)
    image_type = models.ForeignKey(ImageType, on_delete=models.PROTECT)
    image_subtype = models.CharField(max_length=200, null=True, blank=True)
    url = models.URLField()

    def __str__(self):
        return f'{self.image_type}:{self.image_subtype}::{self.url}'

class ModelImage(models.Model):
    model = models.ForeignKey(ShipModel, related_name="images", on_delete=models.PROTECT)
    image = models.ForeignKey(Image, related_name="models", null=True, on_delete = models.PROTECT)

class ShipImage(models.Model):
    ship = models.ForeignKey('Ship', related_name="images", on_delete=models.PROTECT)
    image = models.ForeignKey(Image, related_name="ships", on_delete = models.PROTECT)

class Ship(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    model = models.ForeignKey(ShipModel, null=True, blank=True, related_name="ships", on_delete=models.PROTECT)
    canon = models.CharField(max_length=200, db_index=True)
    callsign = models.CharField(max_length=200, null=True, blank=True, db_index=True)
    name = models.CharField(max_length=200, null=True, blank=True, db_index=True)
    renaming_of = models.ForeignKey('Ship', null=True, blank=True, on_delete=models.PROTECT)
    built = models.ForeignKey(ShipBuildingFacility, null=True, blank=True, on_delete=models.PROTECT)
    profile = models.ForeignKey('ShipProfile', null=True, blank=True, on_delete=models.PROTECT)
    def __str__(self):
        return f"{self.name} ({self.callsign})"

    class Meta:
        ordering = ["callsign", "name"]

class ShipAttested(models.Model):
    ship = models.ForeignKey(Ship, related_name="attested", on_delete=models.PROTECT)
    date = models.FloatField(db_index=True)
    lonlat = models.JSONField(null=True, blank=True)
    ship_status = models.CharField(max_length=200, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ['-date']
        indexes = [models.Index(fields=["ship", "-date"], name="ix_attested_ship_date")]

class LinkSource(models.Model):
    id = models.CharField(max_length=200, primary_key=True)
    name = models.CharField(max_length=200, db_index=True)

    def __str__(self):
        return self.name

class ShipReference(models.Model):
    ship = models.ForeignKey(Ship, related_name="references", on_delete=models.PROTECT)
    source = models.ForeignKey(LinkSource, on_delete=models.PROTECT)
    url = models.URLField()
    
class ShipModelReference(models.Model):
    model = models.ForeignKey(ShipModel, related_name="references", on_delete=models.PROTECT)
    source = models.ForeignKey(LinkSource, on_delete=models.PROTECT)
    address = models.URLField()

class ShipInstanceFeature(models.Model):
    ship = models.ForeignKey(Ship, on_delete=models.PROTECT)
    feature = models.ForeignKey(ShipFeature, on_delete=models.PROTECT)
    redundancy = models.IntegerField(default=1)
    notes = models.TextField(null=True, blank=True)

class ShipInstanceMeasure(models.Model):
    ship = models.ForeignKey(Ship, related_name="measures", on_delete=models.PROTECT)
    measure = models.ForeignKey(ShipMeasure, on_delete=models.PROTECT)
    value = models.CharField(max_length=200)
    source = models.CharField(max_length=200, default="sta")
    notes = models.TextField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["ship", "measure"], name="uniq_shipmeasure")]

class Fleet(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    name = models.CharField(max_length=200)
    wiki = models.URLField(null=True, blank=True)
    ships = models.ManyToManyField(Ship)

    def __str__(self):
        return self.name


class Classification(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    name = models.CharField(max_length=200)

class PersonalTrait(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    canon = models.CharField(max_length=200)



class Species(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name
   
class SpeciesReference(models.Model):
    species = models.ForeignKey(Species, on_delete=models.PROTECT)
    source = models.ForeignKey(LinkSource, on_delete=models.PROTECT)
    url = models.URLField()
    
class SpeciesTrait(models.Model):
    species = models.ForeignKey(Species, on_delete=models.PROTECT)
    trait = models.ForeignKey(PersonalTrait, on_delete=models.PROTECT)
    level = models.IntegerField(null=True, blank=True)

class SpeciesClassification(models.Model):
    species = models.ForeignKey(Species, on_delete=models.PROTECT)
    classification = models.ForeignKey(Classification, on_delete=models.PROTECT)
    value = models.FloatField()
    moment = models.FloatField()



class ShipProfile(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    source = models.CharField(max_length=200, default="sta")

    def __str__(self):
        return f"{self.name}"

class ShipProfileMeasure(models.Model):
    shipProfile = models.ForeignKey(ShipProfile, related_name="measures", on_delete=models.PROTECT)
    measure = models.ForeignKey(ShipMeasure, on_delete=models.PROTECT)
    value = models.CharField(max_length=200)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["shipProfile", "measure"], name="uniq_profilemeasure")]





class Character(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    name = models.CharField(max_length=200)
    canon = models.CharField(max_length=200)
    
    def __str__(self):
        return self.name

class CharacterReference(models.Model):
    character = models.ForeignKey(Character, on_delete=models.PROTECT)
    source = models.ForeignKey(LinkSource, on_delete=models.PROTECT)
    url = models.URLField()

class CharacterSpecies(models.Model):
    character = models.ForeignKey(Character, on_delete=models.PROTECT)
    species = models.ForeignKey(Species, on_delete=models.PROTECT)
    percentage = models.FloatField(default=1)

class CharacterStat(models.Model):
    character = models.ForeignKey(Character, on_delete=models.PROTECT)


class EventType(models.Model):
    id = models.CharField(max_length=64, default=new_uuid, primary_key=True)
    name = models.CharField(max_length=200)
    parent = models.ForeignKey('EventType', null=True, blank=True, on_delete=models.PROTECT)

    def __str__(self):
        if self.parent:
            return f"{self.name} - {self.parent}"
        else:
            return f"{self.name}"

class CharacterTrait(models.Model):
    species = models.ForeignKey(Species, on_delete=models.PROTECT)
    trait = models.ForeignKey(PersonalTrait, on_delete=models.PROTECT)
    level = models.IntegerField(null=True, blank=True)
    
class DeckDescriptor(models.Model):
    name = models.CharField(max_length=200)
    deck = models.JSONField(null=True, blank=True)
    image = models.ForeignKey(Image, on_delete=models.PROTECT)
    walls = models.JSONField(null=True, blank=True)
    styling = models.JSONField(null=True, blank=True)

class ShipModelDeck(models.Model):
    model = models.ForeignKey(ShipModel, related_name="decks", on_delete=models.PROTECT)
    number = models.IntegerField()
    name = models.CharField(max_length=200, null=True, blank=True)
    deck = models.ForeignKey(DeckDescriptor, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f'{self.model} - Deck {self.deck}'

    class Meta:
        constraints = [models.UniqueConstraint(fields=["model", "number"], name="uniq_modeldeck")]

class ShipDeck(models.Model):
    ship = models.ForeignKey(Ship, related_name="decks", on_delete=models.PROTECT)
    number = models.IntegerField()
    name = models.CharField(max_length=200, null=True, blank=True)
    deck = models.ForeignKey(DeckDescriptor, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f'{self.ship} - Deck {self.deck}'

    class Meta:
        constraints = [models.UniqueConstraint(fields=["ship", "number"], name="uniq_shipdeck")]

class CharacterEvent(models.Model):
    character = models.ForeignKey(Character, related_name="event", on_delete=models.CASCADE)
    date = models.FloatField(db_index=True)
    event_type = models.CharField(max_length=200)

    planet = models.CharField(max_length=200, null=True, blank=True)
    ship = models.ForeignKey(Ship, null=True, blank=True, related_name="personnel", on_delete=models.PROTECT)
    role = models.CharField(max_length=200, null=True, blank=True)
    context = models.CharField(max_length=200, null=True, blank=True)
    cobject = models.ForeignKey(Character, related_name="object", null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering=['date']
        indexes = [models.Index(fields=["character", "date"], name="ix_event_char_date")]

class CharacterEventReference(models.Model):
    characterEvent = models.ForeignKey(CharacterEvent, related_name="references", on_delete=models.CASCADE)
    source = models.ForeignKey(LinkSource, on_delete=models.PROTECT)
    url = models.URLField()


class EraReference(models.Model):
    era = models.ForeignKey(Era, on_delete=models.PROTECT)
    source = models.ForeignKey(LinkSource, on_delete=models.PROTECT)
    url = models.URLField()