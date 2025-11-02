#!/usr/bin/env python3
"""
CCModPack Generator - Command Line Interface

A Python script to generate costume customizer mod packs.
This replaces the C# Windows Forms GUI application with a CLI version.

Usage:
    python ccmodpack.py new <workspace_dir>           # Create new project
    python ccmodpack.py open <config_file>            # Open existing project
    python ccmodpack.py export <config_file>          # Export INI files
    python ccmodpack.py validate <config_file>        # Validate configuration
"""

import argparse
import os
import sys
from pathlib import Path
from mod_config import ModProjectConfig
from ini_generator import INIGenerator


def create_new_project(workspace_dir: str):
    """Create a new mod pack project"""
    workspace_path = Path(workspace_dir)

    if not workspace_path.exists():
        print(f"Creating workspace directory: {workspace_dir}")
        workspace_path.mkdir(parents=True, exist_ok=True)

    config = ModProjectConfig()
    config.title = "New Mod Pack"
    config.version = "1.0.0"
    config.costume_customizer_mod = ""

    config_file = workspace_path / "CostumeCustomizerModConfig.xml"

    try:
        config.save_config(str(config_file))
        print(f"✓ Created new project configuration: {config_file}")
        print(f"  Workspace: {workspace_dir}")
        print(f"\nEdit the configuration file and then run:")
        print(f"  python ccmodpack.py export {config_file}")
    except Exception as e:
        print(f"✗ Error creating project: {e}", file=sys.stderr)
        sys.exit(1)


def open_project(config_file: str):
    """Open and display project information"""
    config_path = Path(config_file)

    if not config_path.exists():
        print(f"✗ Configuration file not found: {config_file}", file=sys.stderr)
        sys.exit(1)

    try:
        config = ModProjectConfig.parse_config(str(config_path))

        print(f"✓ Loaded project configuration: {config_file}")
        print(f"\n  Title: {config.title}")
        print(f"  Version: {config.version}")
        print(f"  Costume Customizer Mod: {config.costume_customizer_mod or '(none)'}")
        print(f"\n  Character Mods: {len(config.character_mods)}")

        for char_mod in config.character_mods:
            print(f"    - {char_mod.model.value}")
            print(f"      Items: {len(char_mod.items)}")
            print(f"      Presets: {len(char_mod.presets)}")

            total_options = sum(len(item.options) for item in char_mod.items)
            print(f"      Total Options: {total_options}")

        print(f"\n  Workspace: {config_path.parent}")
    except Exception as e:
        print(f"✗ Error loading project: {e}", file=sys.stderr)
        sys.exit(1)


def export_project(config_file: str, output_dir: str = None):
    """Export INI files from configuration"""
    config_path = Path(config_file)

    if not config_path.exists():
        print(f"✗ Configuration file not found: {config_file}", file=sys.stderr)
        sys.exit(1)

    # Use config directory as output if not specified
    if output_dir is None:
        output_dir = str(config_path.parent)

    output_path = Path(output_dir)
    if not output_path.exists():
        print(f"Creating output directory: {output_dir}")
        output_path.mkdir(parents=True, exist_ok=True)

    try:
        print(f"Loading configuration: {config_file}")
        config = ModProjectConfig.parse_config(str(config_path))

        print(f"Generating INI files...")
        generator = INIGenerator(config)
        generator.generate_inis(str(output_path))

        print(f"\n✓ Successfully exported INI files to: {output_dir}")

        for char_mod in config.character_mods:
            ini_file = INIGenerator.MODEL_TO_INI[char_mod.model]
            print(f"  - {ini_file}")

        print(f"\n  Title: {config.title}")
        print(f"  Version: {config.version}")
    except Exception as e:
        print(f"\n✗ Error exporting INI files: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


def validate_project(config_file: str):
    """Validate project configuration"""
    config_path = Path(config_file)

    if not config_path.exists():
        print(f"✗ Configuration file not found: {config_file}", file=sys.stderr)
        sys.exit(1)

    try:
        print(f"Validating configuration: {config_file}")
        config = ModProjectConfig.parse_config(str(config_path))

        issues = []

        # Basic validation
        if not config.title:
            issues.append("Missing project title")

        if not config.version:
            issues.append("Missing project version")

        # Validate character mods
        for char_mod in config.character_mods:
            model_name = char_mod.model.value

            for item in char_mod.items:
                for option in item.options:
                    # Check solid meshes
                    for i, solid_mesh in enumerate(option.solid_meshes, 1):
                        if solid_mesh.normal_mesh:
                            if not solid_mesh.normal_mesh.index_buffer:
                                issues.append(
                                    f"{model_name} - {item.item_category.value} - "
                                    f"{option.name} - Solid mesh S{i} missing index buffer"
                                )
                            if not solid_mesh.normal_mesh.vertex_buffer:
                                issues.append(
                                    f"{model_name} - {item.item_category.value} - "
                                    f"{option.name} - Solid mesh S{i} missing vertex buffer"
                                )
                            if not solid_mesh.ps0_texture:
                                issues.append(
                                    f"{model_name} - {item.item_category.value} - "
                                    f"{option.name} - Solid mesh S{i} missing PS0 texture"
                                )

                    # Check alpha meshes
                    for i, alpha_mesh in enumerate(option.alpha_meshes, 1):
                        if alpha_mesh.normal_mesh:
                            if not alpha_mesh.normal_mesh.index_buffer:
                                issues.append(
                                    f"{model_name} - {item.item_category.value} - "
                                    f"{option.name} - Alpha mesh A{i} missing index buffer"
                                )
                            if not alpha_mesh.normal_mesh.vertex_buffer:
                                issues.append(
                                    f"{model_name} - {item.item_category.value} - "
                                    f"{option.name} - Alpha mesh A{i} missing vertex buffer"
                                )
                            if not alpha_mesh.ps0_texture:
                                issues.append(
                                    f"{model_name} - {item.item_category.value} - "
                                    f"{option.name} - Alpha mesh A{i} missing PS0 texture"
                                )

        if issues:
            print(f"\n✗ Found {len(issues)} validation issue(s):\n")
            for issue in issues:
                print(f"  - {issue}")
            sys.exit(1)
        else:
            print(f"\n✓ Configuration is valid!")
            print(f"  Project: {config.title} v{config.version}")
            print(f"  Character mods: {len(config.character_mods)}")

    except Exception as e:
        print(f"\n✗ Error validating project: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="CCModPack Generator - Generate costume customizer mod packs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a new project
  python ccmodpack.py new ./my_mod

  # Open and view project info
  python ccmodpack.py open ./my_mod/CostumeCustomizerModConfig.xml

  # Export INI files
  python ccmodpack.py export ./my_mod/CostumeCustomizerModConfig.xml

  # Validate configuration
  python ccmodpack.py validate ./my_mod/CostumeCustomizerModConfig.xml
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # New project command
    new_parser = subparsers.add_parser('new', help='Create new mod pack project')
    new_parser.add_argument('workspace', help='Workspace directory path')

    # Open project command
    open_parser = subparsers.add_parser('open', help='Open and display project info')
    open_parser.add_argument('config', help='Path to CostumeCustomizerModConfig.xml')

    # Export command
    export_parser = subparsers.add_parser('export', help='Export INI files')
    export_parser.add_argument('config', help='Path to CostumeCustomizerModConfig.xml')
    export_parser.add_argument('-o', '--output', help='Output directory (default: config directory)')

    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate project configuration')
    validate_parser.add_argument('config', help='Path to CostumeCustomizerModConfig.xml')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == 'new':
        create_new_project(args.workspace)
    elif args.command == 'open':
        open_project(args.config)
    elif args.command == 'export':
        export_project(args.config, args.output)
    elif args.command == 'validate':
        validate_project(args.config)


if __name__ == '__main__':
    main()
