from django.contrib import admin
from nested_inline.admin import NestedStackedInline, NestedModelAdmin

# Register your models here.

from core.models import * 

def foreign_field(field_name):
    def accessor(obj):
        val = obj
        for part in field_name.split('__'):
            if part  == "count":
                val = val.count()
            else:
                val = getattr(val, part)
        return val
    accessor.__name__ = field_name
    return accessor

ff = foreign_field



class EraReferenceInline(admin.TabularInline):
    model = EraReference

class EraAdmin(admin.ModelAdmin):
    model = Era
    inlines=[EraReferenceInline]


admin.site.register(Era, EraAdmin)

class ShipOperatorAdmin(admin.ModelAdmin):
    model = ShipOperator

admin.site.register(ShipOperator, ShipOperatorAdmin)
class ShipBuildingFacilityAdmin(admin.ModelAdmin):
    model = ShipBuildingFacility
admin.site.register(ShipBuildingFacility, ShipBuildingFacilityAdmin)


class CharacterEventReferenceInline(NestedStackedInline):
    model = CharacterEventReference
    fk_name="characterEvent"
    extra = 1

class CharacterEventInline(NestedStackedInline):
    model = CharacterEvent
    inlines = [CharacterEventReferenceInline]
    fk_name="character"
    extra = 2

    
class CharacterEventShipInline(admin.TabularInline):
    model = CharacterEvent
    fk_name="ship"
    extra = 2

class CharacterReferenceInline(admin.TabularInline):
    model = CharacterReference
    inlines = []

class FeatureTypeAdmin(admin.ModelAdmin):
    model = FeatureType

admin.site.register(FeatureType, FeatureTypeAdmin)
class ShipMeasureAdmin(admin.ModelAdmin):
    model = ShipMeasure
    list_display=["key", "label", 'unit', "sta"]

class ShipMeasureInline(admin.TabularInline):
    model = ShipMeasure
class ShipFeatureInline(admin.TabularInline):
    model = ShipFeature

admin.site.register(ShipMeasure, ShipMeasureAdmin)
class ShipFeatureAdmin(admin.ModelAdmin):
    model = ShipFeature
    list_display=["label", "feature_type", "sta_type"]

admin.site.register(ShipFeature, ShipFeatureAdmin)
class ShipModelFeatureAdmin(admin.ModelAdmin):
    model = ShipModelFeature
    list_display=["model", "feature", "redundancy"]

admin.site.register(ShipModelFeature, ShipModelFeatureAdmin)
class ShipModelMeasureAdmin(admin.ModelAdmin):
    model = ShipModelMeasure
    list_display=["model",  'source', "measure", "value", "notes"]

class ShipModelMeasureInline(admin.TabularInline):
    model = ShipModelMeasure
class ShipModelFeatureInline(admin.TabularInline):
    model = ShipModelFeature

admin.site.register(ShipModelMeasure, ShipModelMeasureAdmin)
class ImageTypeAdmin(admin.ModelAdmin):
    model = ImageType

admin.site.register(ImageType, ImageTypeAdmin)
class ImageAdmin(admin.ModelAdmin):
    list_display=['url', 'image_type', 'image_subtype']
    model = Image

admin.site.register(Image, ImageAdmin)

class ModelImageAdmin(admin.ModelAdmin):
    list_display=['model', 'image']
    model = ModelImage

class ShipImageAdmin(admin.ModelAdmin):
    list_display=['ship', 'image']
    model = ShipImage

admin.site.register(ModelImage, ModelImageAdmin)
admin.site.register(ShipImage, ShipImageAdmin)



class ModelImageInline(admin.TabularInline):
    list_display=['model', 'image']
    model = ModelImage

class ShipImageInline(admin.TabularInline):
    list_display=['ship', 'image']
    model = ShipImage

class ShipInstanceFeatureAdmin(admin.ModelAdmin):
    list_display=["ship",  "feature", ff("feature__sta_type"), "redundancy", "notes"]
    model = ShipInstanceFeature

admin.site.register(ShipInstanceFeature, ShipInstanceFeatureAdmin)


class ShipInstanceMeasureAdmin(admin.ModelAdmin):
    model = ShipInstanceMeasure
admin.site.register(ShipInstanceMeasure, ShipInstanceMeasureAdmin)


class ShipInstanceMeasureInline(admin.TabularInline):
    model = ShipInstanceMeasure

class ShipInstanceFeatureInline(admin.TabularInline):
    model = ShipInstanceFeature


class ShipAttestedAdmin(admin.ModelAdmin):
    model = ShipAttested

admin.site.register(ShipAttested, ShipAttestedAdmin)

class ShipAttestedInline(admin.TabularInline):
    model = ShipAttested

class LinkSourceAdmin(admin.ModelAdmin):
    model = LinkSource
    list_display=["id", "name"]

admin.site.register(LinkSource, LinkSourceAdmin)

class ShipReferenceAdmin(admin.ModelAdmin):
    model = ShipReference

admin.site.register(ShipReference, ShipReferenceAdmin)


class ShipReferenceInline(admin.TabularInline):
    model = ShipReference

class ShipModelReferenceAdmin(admin.ModelAdmin):
    model = ShipModelReference

admin.site.register(ShipModelReference, ShipModelReferenceAdmin)


class ShipModelReferenceInline(admin.TabularInline):
    model = ShipModelReference



class DeckDescriptorAdmin(admin.ModelAdmin):
    model = DeckDescriptor

class ShipModelDeckInilne(admin.TabularInline):
    model = ShipModelDeck

class ShipDeckInline(admin.TabularInline):
    model = ShipDeck

admin.site.register(DeckDescriptor, DeckDescriptorAdmin)


class ShipAdmin(admin.ModelAdmin):
    model = Ship
    search_fields = ['name','callsign']
    list_display=["name",  "callsign", "model", "profile", "canon", "renaming_of", ff('attested__count')]
    inlines = [ShipReferenceInline, ShipInstanceMeasureInline, ShipInstanceFeatureInline, ShipAttestedInline, ShipImageInline, ShipDeckInline, CharacterEventShipInline]

    list_filter = ['model__auxiliary_vessel', 'model__subclass_of','model', 'canon', "model__operator__name", "model__operator__organization"]


admin.site.register(Ship, ShipAdmin)



class ShipModelAdmin(admin.ModelAdmin):
    model = ShipModel
    list_display=["name", "auxiliary_vessel", "subclass_of", "refits", 'first_ship', 'last_ship', ff("operator__name"), ff("operator__organization"), ff('ships__count')]
    inlines = [ShipModelReferenceInline, ShipModelMeasureInline, ShipModelFeatureInline, ModelImageInline, ShipModelDeckInilne]
    list_filter = ["auxiliary_vessel",  "operator__name", "operator__organization", 'era', "subclass_of"]

admin.site.register(ShipModel, ShipModelAdmin)



class EventTypeAdmin(admin.ModelAdmin):
    model = EventType

admin.site.register(EventType, EventTypeAdmin)


class CharacterEventAdmin(admin.ModelAdmin):
    model = CharacterEvent
    list_display = ['character', 'date', 'event_type']


admin.site.register(CharacterEvent, CharacterEventAdmin)


class CharacterSpeciesInline(admin.TabularInline):
    model = CharacterSpecies
    inlines = []


class CharacterAdmin(NestedModelAdmin):
    model = Character
    inlines = [CharacterSpeciesInline, CharacterEventInline, CharacterReferenceInline]

admin.site.register(Character, CharacterAdmin)

class SpeciesAdmin(admin.ModelAdmin):
    model = Species

admin.site.register(Species, SpeciesAdmin)

class SpeciesClassificationAdmin(admin.ModelAdmin):
    model = SpeciesClassification

admin.site.register(SpeciesClassification, SpeciesClassificationAdmin)


class ShipProfileMeasureInline(admin.TabularInline):
    model = ShipProfileMeasure

class ShipProfileMeasureAdmin(admin.ModelAdmin):
    model = ShipProfileMeasure

admin.site.register(ShipProfileMeasure, ShipProfileMeasureAdmin)

class ShipProfileAdmin(admin.ModelAdmin):
    model = ShipProfile
    list_display = ['name']
    inlines = [ShipProfileMeasureInline]

admin.site.register(ShipProfile, ShipProfileAdmin)
