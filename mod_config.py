#!/usr/bin/env python3
"""
CCModPack Configuration Module
Handles XML configuration for costume customizer mod packs
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum
import xml.etree.ElementTree as ET
from xml.dom import minidom


class ModelType(Enum):
    """Character model types"""
    COMMON = "Common"
    HONOKA = "Honoka"
    MARIE_ROSE = "MarieRose"


class Category(Enum):
    """Costume item categories"""
    CHEST = "Chest"
    BRA = "Bra"
    PANTY = "Panty"
    SKIRT = "Skirt"
    GLOVES = "Gloves"
    SHOES = "Shoes"
    ACCESSORY1 = "Accessory1"
    ACCESSORY2 = "Accessory2"
    ACCESSORY3 = "Accessory3"
    ACCESSORY4 = "Accessory4"


class BodyMeshType(Enum):
    """Body mesh part types"""
    TORSO = "Torso"
    BREAST = "Breast"
    GROIN = "Groin"
    ARM = "Arm"
    LEG = "Leg"
    FINGER_NAIL = "FingerNail"
    TOE_NAIL = "ToeNail"


@dataclass
class Mesh:
    """Mesh configuration"""
    is_null: bool = False
    is_default: bool = False
    index_buffer: str = ""
    format: str = ""
    vertex_buffer: str = ""
    stride: Optional[int] = None

    def to_xml(self, parent: ET.Element, tag_name: str):
        """Convert to XML element"""
        mesh_elem = ET.SubElement(parent, tag_name)
        if self.is_null:
            mesh_elem.set("IsNull", "true")
        if self.is_default:
            mesh_elem.set("IsDefault", "true")
        if self.index_buffer:
            ET.SubElement(mesh_elem, "IndexBuffer").text = self.index_buffer
        if self.format:
            ET.SubElement(mesh_elem, "Format").text = self.format
        if self.vertex_buffer:
            ET.SubElement(mesh_elem, "VertexBuffer").text = self.vertex_buffer
        if self.stride is not None:
            ET.SubElement(mesh_elem, "Stride").text = str(self.stride)

    @staticmethod
    def from_xml(elem: Optional[ET.Element]) -> 'Mesh':
        """Parse from XML element"""
        if elem is None:
            return Mesh()

        return Mesh(
            is_null=elem.get("IsNull", "false").lower() == "true",
            is_default=elem.get("IsDefault", "false").lower() == "true",
            index_buffer=elem.findtext("IndexBuffer", ""),
            format=elem.findtext("Format", ""),
            vertex_buffer=elem.findtext("VertexBuffer", ""),
            stride=int(elem.findtext("Stride")) if elem.findtext("Stride") else None
        )


@dataclass
class SkinTexture:
    """Skin texture configuration"""
    skin_slot: str = ""
    filename: str = ""

    def to_xml(self, parent: ET.Element):
        """Convert to XML element"""
        skin_elem = ET.SubElement(parent, "SkinTexture")
        if self.skin_slot:
            skin_elem.set("SkinSlot", self.skin_slot)
        if self.filename:
            skin_elem.set("Filename", self.filename)

    @staticmethod
    def from_xml(elem: ET.Element) -> 'SkinTexture':
        """Parse from XML element"""
        return SkinTexture(
            skin_slot=elem.get("SkinSlot", ""),
            filename=elem.get("Filename", "")
        )


@dataclass
class BodyMesh(Mesh):
    """Body mesh configuration with textures"""
    mesh_type: BodyMeshType = BodyMeshType.TORSO
    skin_textures: List[SkinTexture] = field(default_factory=list)
    tan_texture: str = ""

    def to_xml(self, parent: ET.Element):
        """Convert to XML element"""
        body_mesh = ET.SubElement(parent, "BodyMesh")
        body_mesh.set("MeshType", self.mesh_type.value)
        if self.is_null:
            body_mesh.set("IsNull", "true")
        if self.is_default:
            body_mesh.set("IsDefault", "true")

        if self.index_buffer:
            ET.SubElement(body_mesh, "IndexBuffer").text = self.index_buffer
        if self.format:
            ET.SubElement(body_mesh, "Format").text = self.format
        if self.vertex_buffer:
            ET.SubElement(body_mesh, "VertexBuffer").text = self.vertex_buffer
        if self.stride is not None:
            ET.SubElement(body_mesh, "Stride").text = str(self.stride)

        for skin_tex in self.skin_textures:
            skin_tex.to_xml(body_mesh)

        if self.tan_texture:
            ET.SubElement(body_mesh, "TanTexture").text = self.tan_texture

    @staticmethod
    def from_xml(elem: ET.Element) -> 'BodyMesh':
        """Parse from XML element"""
        mesh_type_str = elem.get("MeshType", "Torso")
        mesh_type = BodyMeshType(mesh_type_str)

        skin_textures = [SkinTexture.from_xml(st) for st in elem.findall("SkinTexture")]

        return BodyMesh(
            mesh_type=mesh_type,
            is_null=elem.get("IsNull", "false").lower() == "true",
            is_default=elem.get("IsDefault", "false").lower() == "true",
            index_buffer=elem.findtext("IndexBuffer", ""),
            format=elem.findtext("Format", ""),
            vertex_buffer=elem.findtext("VertexBuffer", ""),
            stride=int(elem.findtext("Stride")) if elem.findtext("Stride") else None,
            skin_textures=skin_textures,
            tan_texture=elem.findtext("TanTexture", "")
        )


@dataclass
class MeshSlot:
    """Mesh slot configuration"""
    normal_mesh: Mesh = field(default_factory=Mesh)
    shadow_mesh: Mesh = field(default_factory=lambda: Mesh(is_default=True))
    ps0_texture: str = ""
    ps1_texture: str = ""
    ps2_texture: str = ""
    pscb2_buffer: str = ""

    def to_xml(self, parent: ET.Element, tag_name: str):
        """Convert to XML element"""
        slot_elem = ET.SubElement(parent, tag_name)

        if self.normal_mesh:
            self.normal_mesh.to_xml(slot_elem, "NormalMesh")
        if self.shadow_mesh:
            self.shadow_mesh.to_xml(slot_elem, "ShadowMesh")

        if self.ps0_texture:
            ET.SubElement(slot_elem, "PST0Texture").text = self.ps0_texture
        if self.ps1_texture:
            ET.SubElement(slot_elem, "PST1Texture").text = self.ps1_texture
        if self.ps2_texture:
            ET.SubElement(slot_elem, "PST2Texture").text = self.ps2_texture
        if self.pscb2_buffer:
            ET.SubElement(slot_elem, "PSCB2Buffer").text = self.pscb2_buffer

    @staticmethod
    def from_xml(elem: ET.Element) -> 'MeshSlot':
        """Parse from XML element"""
        return MeshSlot(
            normal_mesh=Mesh.from_xml(elem.find("NormalMesh")),
            shadow_mesh=Mesh.from_xml(elem.find("ShadowMesh")),
            ps0_texture=elem.findtext("PST0Texture", ""),
            ps1_texture=elem.findtext("PST1Texture", ""),
            ps2_texture=elem.findtext("PST2Texture", ""),
            pscb2_buffer=elem.findtext("PSCB2Buffer", "")
        )


@dataclass
class Option:
    """Costume option configuration"""
    name: str = ""
    solid_meshes: List[MeshSlot] = field(default_factory=list)
    alpha_meshes: List[MeshSlot] = field(default_factory=list)
    body_meshes: List[BodyMesh] = field(default_factory=list)

    def to_xml(self, parent: ET.Element):
        """Convert to XML element"""
        option_elem = ET.SubElement(parent, "Option")
        ET.SubElement(option_elem, "Name").text = self.name

        for solid_mesh in self.solid_meshes:
            solid_mesh.to_xml(option_elem, "SolidMesh")

        for alpha_mesh in self.alpha_meshes:
            alpha_mesh.to_xml(option_elem, "AlphaMesh")

        for body_mesh in self.body_meshes:
            body_mesh.to_xml(option_elem)

    @staticmethod
    def from_xml(elem: ET.Element) -> 'Option':
        """Parse from XML element"""
        return Option(
            name=elem.findtext("Name", ""),
            solid_meshes=[MeshSlot.from_xml(sm) for sm in elem.findall("SolidMesh")],
            alpha_meshes=[MeshSlot.from_xml(am) for am in elem.findall("AlphaMesh")],
            body_meshes=[BodyMesh.from_xml(bm) for bm in elem.findall("BodyMesh")]
        )


@dataclass
class Item:
    """Costume item configuration"""
    item_category: Category = Category.CHEST
    item_name: str = ""
    icon: str = ""
    preview: str = ""
    options: List[Option] = field(default_factory=list)

    def to_xml(self, parent: ET.Element):
        """Convert to XML element"""
        item_elem = ET.SubElement(parent, "Item")
        item_elem.set("ItemCategory", self.item_category.value)

        ET.SubElement(item_elem, "ItemName").text = self.item_name
        if self.icon:
            ET.SubElement(item_elem, "Icon").text = self.icon
        if self.preview:
            ET.SubElement(item_elem, "Preview").text = self.preview

        for option in self.options:
            option.to_xml(item_elem)

    @staticmethod
    def from_xml(elem: ET.Element) -> 'Item':
        """Parse from XML element"""
        category_str = elem.get("ItemCategory", "Chest")
        category = Category(category_str)

        return Item(
            item_category=category,
            item_name=elem.findtext("ItemName", ""),
            icon=elem.findtext("Icon", ""),
            preview=elem.findtext("Preview", ""),
            options=[Option.from_xml(opt) for opt in elem.findall("Option")]
        )


@dataclass
class PresetOption:
    """Preset option configuration"""
    preset_item: Category = Category.CHEST
    option: int = -1

    def to_xml(self, parent: ET.Element):
        """Convert to XML element"""
        preset_opt = ET.SubElement(parent, "PresetOption")
        preset_opt.set("Category", self.preset_item.value)
        preset_opt.set("Option", str(self.option))

    @staticmethod
    def from_xml(elem: ET.Element) -> 'PresetOption':
        """Parse from XML element"""
        category_str = elem.get("Category", "Chest")
        category = Category(category_str)

        return PresetOption(
            preset_item=category,
            option=int(elem.get("Option", "-1"))
        )


@dataclass
class Preset:
    """Preset configuration"""
    name: str = ""
    preset_options: List[PresetOption] = field(default_factory=list)

    def to_xml(self, parent: ET.Element):
        """Convert to XML element"""
        preset_elem = ET.SubElement(parent, "Preset")
        preset_elem.set("Name", self.name)

        for preset_opt in self.preset_options:
            preset_opt.to_xml(preset_elem)

    @staticmethod
    def from_xml(elem: ET.Element) -> 'Preset':
        """Parse from XML element"""
        return Preset(
            name=elem.get("Name", ""),
            preset_options=[PresetOption.from_xml(po) for po in elem.findall("PresetOption")]
        )


@dataclass
class CharacterProject:
    """Character model configuration"""
    model: ModelType = ModelType.COMMON
    icon_file: str = ""
    preview_file: str = ""
    presets: List[Preset] = field(default_factory=list)
    items: List[Item] = field(default_factory=list)

    def to_xml(self, parent: ET.Element):
        """Convert to XML element"""
        model_config = ET.SubElement(parent, "ModelConfig")
        ET.SubElement(model_config, "ModelType").text = self.model.value

        if self.icon_file:
            ET.SubElement(model_config, "IconFile").text = self.icon_file
        if self.preview_file:
            ET.SubElement(model_config, "PreviewFile").text = self.preview_file

        if self.presets:
            presets_elem = ET.SubElement(model_config, "Presets")
            for preset in self.presets:
                preset.to_xml(presets_elem)

        for item in self.items:
            item.to_xml(model_config)

    @staticmethod
    def from_xml(elem: ET.Element) -> 'CharacterProject':
        """Parse from XML element"""
        model_str = elem.findtext("ModelType", "Common")
        model = ModelType(model_str)

        presets_elem = elem.find("Presets")
        presets = []
        if presets_elem is not None:
            presets = [Preset.from_xml(p) for p in presets_elem.findall("Preset")]

        return CharacterProject(
            model=model,
            icon_file=elem.findtext("IconFile", ""),
            preview_file=elem.findtext("PreviewFile", ""),
            presets=presets,
            items=[Item.from_xml(item) for item in elem.findall("Item")]
        )


@dataclass
class ModProjectConfig:
    """Main mod project configuration"""
    title: str = ""
    version: str = ""
    costume_customizer_mod: str = ""
    character_mods: List[CharacterProject] = field(default_factory=list)

    @staticmethod
    def parse_config(filepath: str) -> 'ModProjectConfig':
        """Parse configuration from XML file"""
        tree = ET.parse(filepath)
        root = tree.getroot()

        return ModProjectConfig(
            title=root.findtext("Title", ""),
            version=root.findtext("ModVersion", ""),
            costume_customizer_mod=root.findtext("CostumeCustomizerMod", ""),
            character_mods=[CharacterProject.from_xml(mc) for mc in root.findall("ModelConfig")]
        )

    def save_config(self, filepath: str):
        """Save configuration to XML file"""
        root = ET.Element("ModProjectConfig")

        ET.SubElement(root, "Title").text = self.title
        ET.SubElement(root, "ModVersion").text = self.version
        ET.SubElement(root, "CostumeCustomizerMod").text = self.costume_customizer_mod

        for char_mod in self.character_mods:
            char_mod.to_xml(root)

        # Pretty print XML
        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(xml_str)
