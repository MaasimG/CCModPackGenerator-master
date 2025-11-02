# CCModPackGenerator - Python Version

A Python command-line tool for generating costume customizer mod packs. This is a port of the original C# Windows Forms GUI application to a cross-platform Python CLI script.

## Features

- **XML Configuration Management**: Load and save mod pack configurations
- **INI Generation**: Generate game mod INI files from XML configs
- **Multi-Character Support**: Support for Common, Honoka, and Marie Rose character models
- **Validation**: Validate configuration files before export
- **Cross-Platform**: Works on Windows, Linux, and macOS

## Requirements

- Python 3.7 or higher
- No external dependencies (uses only Python standard library)

## Installation

No installation required. Just ensure you have Python 3.7+ installed:

```bash
python --version
```

## Usage

### Create a New Project

```bash
python ccmodpack.py new ./my_mod_project
```

This creates a new workspace directory with a default configuration file.

### View Project Information

```bash
python ccmodpack.py open ./my_mod_project/CostumeCustomizerModConfig.xml
```

Displays project details including title, version, character mods, and item counts.

### Export INI Files

```bash
python ccmodpack.py export ./my_mod_project/CostumeCustomizerModConfig.xml
```

Generates INI files (Common.ini, Honoka.ini, Marie.ini) in the project directory.

You can also specify a custom output directory:

```bash
python ccmodpack.py export ./my_mod_project/CostumeCustomizerModConfig.xml -o ./output
```

### Validate Configuration

```bash
python ccmodpack.py validate ./my_mod_project/CostumeCustomizerModConfig.xml
```

Checks the configuration for common issues like missing buffers or textures.

## Configuration Structure

The XML configuration file (`CostumeCustomizerModConfig.xml`) contains:

- **Title**: Mod pack name
- **ModVersion**: Version number
- **CostumeCustomizerMod**: Base mod reference
- **ModelConfig**: Character-specific configurations
  - **ModelType**: Common, Honoka, or MarieRose
  - **Items**: Costume items (Chest, Bra, Panty, Skirt, etc.)
  - **Options**: Variations for each item
  - **Presets**: Pre-configured costume sets

### Example Configuration Structure

```xml
<?xml version="1.0" ?>
<ModProjectConfig>
  <Title>My Costume Mod</Title>
  <ModVersion>1.0.0</ModVersion>
  <CostumeCustomizerMod>base_mod</CostumeCustomizerMod>
  <ModelConfig>
    <ModelType>Common</ModelType>
    <IconFile>icons/preset.png</IconFile>
    <PreviewFile>previews/preset.png</PreviewFile>
    <Item ItemCategory="Chest">
      <ItemName>Custom Top</ItemName>
      <Icon>icons/chest.png</Icon>
      <Preview>previews/chest.png</Preview>
      <Option>
        <Name>Variant1</Name>
        <SolidMesh>
          <NormalMesh>
            <IndexBuffer>meshes/top_ib.buf</IndexBuffer>
            <Format>DXGI_FORMAT_R16_UINT</Format>
            <VertexBuffer>meshes/top_vb.buf</VertexBuffer>
            <Stride>40</Stride>
          </NormalMesh>
          <PST0Texture>textures/top_diffuse.dds</PST0Texture>
        </SolidMesh>
      </Option>
    </Item>
  </ModelConfig>
</ModProjectConfig>
```

## File Structure

```
CCModPackGenerator-master/
├── ccmodpack.py          # Main CLI script
├── mod_config.py         # Configuration data classes and XML parsing
├── ini_generator.py      # INI file generation logic
├── requirements.txt      # Python dependencies (none required)
├── README_PYTHON.md      # This file
└── README.md            # Original README
```

## Differences from C# Version

### Removed Features
- **GUI Interface**: Replaced with command-line interface
- **Visual Editors**: Mesh builder, resource builder, costume builder GUIs
- **Interactive Forms**: All operations are now CLI-based

### Equivalent Functionality
| C# GUI Feature | Python CLI Equivalent |
|----------------|----------------------|
| File → New | `python ccmodpack.py new <dir>` |
| File → Open | `python ccmodpack.py open <config>` |
| File → Save | Edit XML directly, or use config API |
| File → Export | `python ccmodpack.py export <config>` |
| Validation | `python ccmodpack.py validate <config>` |

### Advantages of Python Version
- Cross-platform (Windows, Linux, macOS)
- No .NET Framework dependency
- Scriptable and automatable
- Version control friendly (no binary files)
- Easy to integrate into build pipelines

## Programmatic Usage

You can also use the modules directly in your Python scripts:

```python
from mod_config import ModProjectConfig, CharacterProject, ModelType
from ini_generator import INIGenerator

# Load configuration
config = ModProjectConfig.parse_config("path/to/config.xml")

# Modify configuration
config.title = "Updated Mod Pack"
config.version = "2.0.0"

# Save configuration
config.save_config("path/to/config.xml")

# Generate INI files
generator = INIGenerator(config)
generator.generate_inis("output/directory")
```

## Troubleshooting

### "Configuration file not found"
Ensure the path to your XML configuration file is correct.

### "Missing format for [filename]"
All mesh index buffers require a format specification (usually `DXGI_FORMAT_R16_UINT`).

### "Index Buffer (IB) must not be empty"
All mesh slots with a normal mesh must have both an index buffer and vertex buffer defined.

### "Stride must not be empty or 0"
Vertex buffers require a stride value (typically 32, 40, or 48 bytes).

## Contributing

This is a port of the original C# application. To contribute:

1. Test with existing mod configurations
2. Report issues with specific XML examples
3. Suggest CLI improvements
4. Add validation rules

## License

See LICENSE file for details.

## Credits

- Original C# version: CCModPackGenerator
- Python port: Converted to CLI for cross-platform compatibility
