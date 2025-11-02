#!/usr/bin/env python3
"""
INI Generator Module
Generates INI files for costume customizer mods
"""

import os
from typing import Dict, Optional
from mod_config import (
    ModProjectConfig, CharacterProject, Item, Option, MeshSlot,
    BodyMesh, ModelType, Category, BodyMeshType
)


class CategoryMetadata:
    """Metadata for costume categories"""

    def __init__(self, slot: str, default_icon: str, default_preview: str, header: str):
        self.slot = slot
        self.default_icon = default_icon
        self.default_preview = default_preview
        self.header = header


class INIGenerator:
    """Generates INI configuration files for mods"""

    MOD_PATH = r"Mods\Costumes\CostumeCustomizer\ "[:-1]

    # Static mappings
    MODEL_TO_INI = {
        ModelType.COMMON: "Common.ini",
        ModelType.HONOKA: "Honoka.ini",
        ModelType.MARIE_ROSE: "Marie.ini"
    }

    CATEGORY_DEFAULTS = {
        Category.CHEST: CategoryMetadata("1", "../shared/Chest_Icon.png", "", "Chest"),
        Category.BRA: CategoryMetadata("2", "../shared/Bra_Icon.png", "", "Bra"),
        Category.PANTY: CategoryMetadata("3", "../shared/Panty_Icon.png", "", "Panty"),
        Category.SKIRT: CategoryMetadata("4", "../shared/Skirt_Icon.png", "", "Skirt"),
        Category.GLOVES: CategoryMetadata("5", "../shared/Glove_Icon.png", "", "Glove"),
        Category.SHOES: CategoryMetadata("6", "../shared/Shoe_Icon.png", "", "Shoes"),
        Category.ACCESSORY1: CategoryMetadata("7", "../shared/Accessory_1_Icon.png", "", "Accessory1"),
        Category.ACCESSORY2: CategoryMetadata("8", "../shared/Accessory_2_Icon.png", "", "Accessory2"),
        Category.ACCESSORY3: CategoryMetadata("9", "../shared/Accessory_3_Icon.png", "", "Accessory3"),
        Category.ACCESSORY4: CategoryMetadata("10", "../shared/Accessory_4_Icon.png", "", "Accessory4")
    }

    BODY_MESH_TYPE_RES_NAME = {
        BodyMeshType.TORSO: "BodyChest",
        BodyMeshType.BREAST: "BodyBreast",
        BodyMeshType.GROIN: "BodyGroin",
        BodyMeshType.ARM: "BodyArms",
        BodyMeshType.LEG: "BodyLegs",
        BodyMeshType.FINGER_NAIL: "FingerNails",
        BodyMeshType.TOE_NAIL: "ToeNails"
    }

    PRESET_DEFAULTS = CategoryMetadata("0", "../shared/Chest_Icon.png", "", "")

    # Suffixes
    VB_SUFFIX = "_VB"
    IB_SUFFIX = "_IB"
    TAN_SUFFIX = "_TAN"
    SKIN_SUFFIX = "_SKIN"
    PS0_SUFFIX = "_PS0"
    PS1_SUFFIX = "_PS1"
    PS2_SUFFIX = "_PS2"
    PSCB2_SUFFIX = "_PSCB2"
    SVB_SUFFIX = "_SVB"
    SIB_SUFFIX = "_SIB"

    ICON_SLOT = "Icon"
    PREVIEW_SLOT = "Preview"
    RESOURCE_PREFIX = "Resource"

    def __init__(self, config: ModProjectConfig):
        self.config = config
        self.filename_to_resource: Dict[str, str] = {}
        self.resource_content: Dict[str, str] = {}

    @staticmethod
    def correct_resource_name(original_name: str) -> str:
        """Clean resource name by removing special characters"""
        return (original_name
                .replace(" ", "_")
                .replace("&", "")
                .replace("@", "")
                .replace("$", "")
                .replace("#", "")
                .replace("^", ""))

    def cache_texture_resource(self, filename: str, name: str):
        """Cache a texture resource"""
        if filename:
            self.cache_resource(False, filename, f"filename={filename}",
                                self.correct_resource_name(name))

    def cache_vb_resource(self, filename: str, stride: Optional[int], name: str):
        """Cache a vertex buffer resource"""
        if filename and stride is not None:
            content = f"type=Buffer\nstride={stride}\nfilename={filename}\n"
            self.cache_resource(False, filename, content, self.correct_resource_name(name))

    def cache_ib_resource(self, filename: str, format_str: str, name: str):
        """Cache an index buffer resource"""
        if not filename or not format_str:
            raise Exception(f"Missing format for {filename}")

        content = f"type=Buffer\nformat={format_str}\nfilename={filename}\n"
        self.cache_resource(False, filename, content, self.correct_resource_name(name))

    def cache_constant_buffer_resource(self, filename: str, name: str):
        """Cache a constant buffer resource"""
        if filename:
            content = f"type=Buffer\nfilename={filename}\n"
            self.cache_resource(False, filename, content, self.correct_resource_name(name))

    def cache_required_texture_resource(self, filename: str, name: str, default_filename: str):
        """Cache a required texture resource with default fallback"""
        if not filename:
            filename = default_filename

        content = f"filename={filename}" if filename else ""
        self.cache_resource(True, filename, content, name)

    def cache_resource(self, required: bool, key: str, resource_content: str, name: str):
        """Cache a resource with the given content"""
        if not required and key in self.filename_to_resource:
            # Already cached
            return

        resource_name = self.RESOURCE_PREFIX + name

        if required:
            if resource_name in self.resource_content:
                raise Exception("Duplicate on required resource name.")
        else:
            incrementer = 0
            test_resource_name = resource_name
            while test_resource_name in self.resource_content:
                incrementer += 1
                test_resource_name = resource_name + str(incrementer)
            resource_name = test_resource_name

        self.filename_to_resource[key] = resource_name
        self.resource_content[resource_name] = resource_content

    def cache_resources(self, chara_proj: CharacterProject):
        """Cache all resources for a character project"""
        self.resource_content.clear()
        self.filename_to_resource.clear()

        # Cache icon and preview
        self.cache_required_texture_resource(
            chara_proj.icon_file,
            self.ICON_SLOT + self.PRESET_DEFAULTS.slot,
            self.PRESET_DEFAULTS.default_icon
        )
        self.cache_required_texture_resource(
            chara_proj.preview_file,
            self.PREVIEW_SLOT + self.PRESET_DEFAULTS.slot,
            self.PRESET_DEFAULTS.default_preview
        )

        # Cache item icons and previews
        for item in chara_proj.items:
            cat_defaults = self.CATEGORY_DEFAULTS[item.item_category]
            self.cache_required_texture_resource(
                item.icon,
                self.ICON_SLOT + cat_defaults.slot,
                cat_defaults.default_icon
            )
            self.cache_required_texture_resource(
                item.preview,
                self.PREVIEW_SLOT + cat_defaults.slot,
                cat_defaults.default_preview
            )

        # Cache meshes and textures
        for item in chara_proj.items:
            for option in item.options:
                # Solid meshes
                for i, solid_mesh in enumerate(option.solid_meshes, 1):
                    self._cache_mesh_slot(solid_mesh, option.name, f"S{i}")

                # Alpha meshes
                for i, alpha_mesh in enumerate(option.alpha_meshes, 1):
                    self._cache_mesh_slot(alpha_mesh, option.name, f"A{i}")

                # Body meshes
                for body_mesh in option.body_meshes:
                    if not body_mesh.is_null and not body_mesh.is_default:
                        self._validate_body_mesh(body_mesh, chara_proj.model, item.item_category, option.name)
                        self._cache_body_mesh(body_mesh, option.name)

    def _cache_mesh_slot(self, mesh_slot: MeshSlot, option_name: str, mesh_id: str):
        """Cache a mesh slot's resources"""
        # Normal mesh
        if mesh_slot.normal_mesh and mesh_slot.normal_mesh.index_buffer:
            self.cache_ib_resource(
                mesh_slot.normal_mesh.index_buffer,
                mesh_slot.normal_mesh.format,
                f"{option_name}{mesh_id}{self.IB_SUFFIX}"
            )
            self.cache_vb_resource(
                mesh_slot.normal_mesh.vertex_buffer,
                mesh_slot.normal_mesh.stride,
                f"{option_name}{mesh_id}{self.VB_SUFFIX}"
            )

        # Shadow mesh
        if (mesh_slot.shadow_mesh and not mesh_slot.shadow_mesh.is_null
                and not mesh_slot.shadow_mesh.is_default):
            self.cache_ib_resource(
                mesh_slot.shadow_mesh.index_buffer,
                mesh_slot.shadow_mesh.format,
                f"{option_name}{mesh_id}{self.SIB_SUFFIX}"
            )
            self.cache_vb_resource(
                mesh_slot.shadow_mesh.vertex_buffer,
                mesh_slot.shadow_mesh.stride,
                f"{option_name}{mesh_id}{self.SVB_SUFFIX}"
            )

        # Textures
        if mesh_slot.ps0_texture:
            self.cache_texture_resource(mesh_slot.ps0_texture, f"{option_name}{mesh_id}{self.PS0_SUFFIX}")
        if mesh_slot.ps1_texture:
            self.cache_texture_resource(mesh_slot.ps1_texture, f"{option_name}{mesh_id}{self.PS1_SUFFIX}")
        if mesh_slot.ps2_texture:
            self.cache_texture_resource(mesh_slot.ps2_texture, f"{option_name}{mesh_id}{self.PS2_SUFFIX}")
        if mesh_slot.pscb2_buffer:
            self.cache_constant_buffer_resource(mesh_slot.pscb2_buffer,
                                                 f"{option_name}{mesh_id}{self.PSCB2_SUFFIX}")

    def _cache_body_mesh(self, body_mesh: BodyMesh, option_name: str):
        """Cache body mesh resources"""
        res_name = self.BODY_MESH_TYPE_RES_NAME[body_mesh.mesh_type]

        self.cache_ib_resource(
            body_mesh.index_buffer,
            body_mesh.format,
            f"{option_name}{res_name}{self.IB_SUFFIX}"
        )
        self.cache_vb_resource(
            body_mesh.vertex_buffer,
            body_mesh.stride,
            f"{option_name}{res_name}{self.VB_SUFFIX}"
        )

        if body_mesh.tan_texture:
            self.cache_texture_resource(
                body_mesh.tan_texture,
                f"{option_name}{res_name}{self.TAN_SUFFIX}"
            )

        if body_mesh.skin_textures:
            for skin_texture in body_mesh.skin_textures:
                if skin_texture.filename:
                    self.cache_texture_resource(
                        skin_texture.filename,
                        f"{option_name}{res_name}{skin_texture.skin_slot}{self.SKIN_SUFFIX}"
                    )

    def _validate_body_mesh(self, body_mesh: BodyMesh, model: ModelType,
                            category: Category, option_name: str):
        """Validate body mesh has required fields"""
        if not body_mesh.index_buffer:
            raise Exception(
                f"Body Mesh Index Buffer (IB) must not be empty. "
                f"Model: {model.value}; Category: {category.value}; "
                f"Option: {option_name}; Body Mesh: {body_mesh.mesh_type.value}"
            )
        if not body_mesh.vertex_buffer:
            raise Exception(
                f"Body Mesh Vertex Buffer (VB) must not be empty. "
                f"Model: {model.value}; Category: {category.value}; "
                f"Option: {option_name}; Body Mesh: {body_mesh.mesh_type.value}"
            )
        if not body_mesh.format:
            raise Exception(
                f"Body Mesh Format must not be empty. "
                f"Model: {model.value}; Category: {category.value}; "
                f"Option: {option_name}; Body Mesh: {body_mesh.mesh_type.value}"
            )
        if not body_mesh.stride or body_mesh.stride == 0:
            raise Exception(
                f"Body Mesh Stride must not be empty or 0. "
                f"Model: {model.value}; Category: {category.value}; "
                f"Option: {option_name}; Body Mesh: {body_mesh.mesh_type.value}"
            )

    def generate_inis(self, workspace_directory: str):
        """Generate INI files for all character projects"""
        for chara_proj in self.config.character_mods:
            reference_ini = self.MODEL_TO_INI[chara_proj.model]

            self.cache_resources(chara_proj)

            lines = []

            # Header
            lines.append("[ResourceIcon]")
            lines.append("[ResourcePreview]")
            lines.append("")
            lines.append("; Check options based on available")
            lines.append("[CommandListSelect]")

            # Category selector
            for i in range(11):
                if i == 0:
                    lines.append(f"if $\\{self.MOD_PATH}{reference_ini}\\currentCategory == {i}")
                else:
                    lines.append(f"else if $\\{self.MOD_PATH}{reference_ini}\\currentCategory == {i}")
                lines.append(f"  run = CommandListSelect{i}")

            lines.append("endif")
            lines.append("")

            # Preset selector
            lines.append("[CommandListSelect0]")

            for i, preset in enumerate(chara_proj.presets, 1):
                lines.append("")
                lines.append(f"if $\\{self.MOD_PATH}{reference_ini}\\currentOption == {i}")
                lines.append(f"  ; Option {i} - {preset.name}")

                for preset_opt in preset.preset_options:
                    lines.append(
                        f"  $\\{self.MOD_PATH}{reference_ini}\\currentOption = {preset_opt.option}"
                    )
                    cat_slot = self.CATEGORY_DEFAULTS[preset_opt.preset_item].slot
                    lines.append(f"  run = CommandListSelect{cat_slot}")

                lines.append("endif")

            # Items
            for item in chara_proj.items:
                self._append_item(chara_proj.model, reference_ini, item, lines)

            # Resources
            for resource_name, resource_content in self.resource_content.items():
                lines.append("")
                lines.append(f"[{resource_name}]")
                lines.append(resource_content)

            # Write file
            output_path = os.path.join(workspace_directory, reference_ini)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))

    def _append_item(self, model: ModelType, reference_ini: str, item: Item, lines: list):
        """Append item configuration to INI lines"""
        cat_defaults = self.CATEGORY_DEFAULTS[item.item_category]

        lines.append(f"; {cat_defaults.header}")
        lines.append(f"[CommandListSelect{cat_defaults.slot}]")

        for i, option in enumerate(item.options, 1):
            lines.append(f"if $\\{self.MOD_PATH}{reference_ini}\\currentOption == {i}")
            lines.append(f"  ; Option {i} - {option.name}")

            # Body meshes
            for body_mesh in option.body_meshes:
                if not body_mesh.is_default:
                    res_name = self.BODY_MESH_TYPE_RES_NAME[body_mesh.mesh_type]

                    if body_mesh.is_null:
                        lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{res_name}IB = null")
                        lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{res_name}VB = null")
                    else:
                        if body_mesh.index_buffer in self.filename_to_resource:
                            res_ref = self.filename_to_resource[body_mesh.index_buffer]
                            lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{res_name}IB = ref {res_ref}")

                        if body_mesh.vertex_buffer in self.filename_to_resource:
                            res_ref = self.filename_to_resource[body_mesh.vertex_buffer]
                            lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{res_name}VB = ref {res_ref}")

                        if body_mesh.tan_texture and body_mesh.tan_texture in self.filename_to_resource:
                            res_ref = self.filename_to_resource[body_mesh.tan_texture]
                            lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{res_name}PS3 = {res_ref}")

                        if body_mesh.skin_textures:
                            for skin_tex in body_mesh.skin_textures:
                                if skin_tex.filename and skin_tex.filename in self.filename_to_resource:
                                    res_ref = self.filename_to_resource[skin_tex.filename]
                                    lines.append(
                                        f"  Resource\\{self.MOD_PATH}{reference_ini}\\"
                                        f"{skin_tex.skin_slot}{res_name}PS0 = {res_ref}"
                                    )

            # Solid meshes
            for j, solid_mesh in enumerate(option.solid_meshes, 1):
                self._append_mesh_slot(
                    solid_mesh, reference_ini, cat_defaults.header, f"S{j}", lines
                )

            # Alpha meshes
            for j, alpha_mesh in enumerate(option.alpha_meshes, 1):
                self._append_mesh_slot(
                    alpha_mesh, reference_ini, cat_defaults.header, f"A{j}", lines
                )

            lines.append("endif")
            lines.append("")

    def _append_mesh_slot(self, mesh_slot: MeshSlot, reference_ini: str,
                          header: str, mesh_id: str, lines: list):
        """Append mesh slot configuration to INI lines"""
        # Normal mesh
        if mesh_slot.normal_mesh and mesh_slot.normal_mesh.index_buffer:
            if mesh_slot.normal_mesh.index_buffer in self.filename_to_resource:
                res_ref = self.filename_to_resource[mesh_slot.normal_mesh.index_buffer]
                lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}IB = ref {res_ref}")

            if mesh_slot.normal_mesh.vertex_buffer in self.filename_to_resource:
                res_ref = self.filename_to_resource[mesh_slot.normal_mesh.vertex_buffer]
                lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}VB = ref {res_ref}")

        # Shadow mesh handling
        if not mesh_slot.shadow_mesh or mesh_slot.shadow_mesh.is_default:
            # Use normal mesh for shadow
            if mesh_slot.normal_mesh and mesh_slot.normal_mesh.index_buffer:
                if mesh_slot.normal_mesh.index_buffer in self.filename_to_resource:
                    res_ref = self.filename_to_resource[mesh_slot.normal_mesh.index_buffer]
                    lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}SIB = ref {res_ref}")

                if mesh_slot.normal_mesh.vertex_buffer in self.filename_to_resource:
                    res_ref = self.filename_to_resource[mesh_slot.normal_mesh.vertex_buffer]
                    lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}SVB = ref {res_ref}")
        elif not mesh_slot.shadow_mesh.is_null:
            # Custom shadow mesh
            if mesh_slot.shadow_mesh.index_buffer in self.filename_to_resource:
                res_ref = self.filename_to_resource[mesh_slot.shadow_mesh.index_buffer]
                lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}SIB = ref {res_ref}")

            if mesh_slot.shadow_mesh.vertex_buffer in self.filename_to_resource:
                res_ref = self.filename_to_resource[mesh_slot.shadow_mesh.vertex_buffer]
                lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}SVB = ref {res_ref}")

        # Textures and buffers
        if mesh_slot.ps0_texture and mesh_slot.ps0_texture in self.filename_to_resource:
            res_ref = self.filename_to_resource[mesh_slot.ps0_texture]
            lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}PS0 = {res_ref}")

        if mesh_slot.ps1_texture and mesh_slot.ps1_texture in self.filename_to_resource:
            res_ref = self.filename_to_resource[mesh_slot.ps1_texture]
            lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}PS1 = {res_ref}")

        if mesh_slot.ps2_texture and mesh_slot.ps2_texture in self.filename_to_resource:
            res_ref = self.filename_to_resource[mesh_slot.ps2_texture]
            lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}PS2 = {res_ref}")

        if mesh_slot.pscb2_buffer and mesh_slot.pscb2_buffer in self.filename_to_resource:
            res_ref = self.filename_to_resource[mesh_slot.pscb2_buffer]
            lines.append(f"  Resource\\{self.MOD_PATH}{reference_ini}\\{header}{mesh_id}PSCB2 = {res_ref}")

        lines.append("")
