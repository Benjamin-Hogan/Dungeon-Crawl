# MULTIVERSE RPG

**Version 0.1.0 - Initial Setup**

A text-based RPG where every playthrough creates ripples across a persistent multiverse. Create unique characters, adventure through branching narratives with full RPG mechanics, and watch past choices echo into future runs.

---

## Features

- **Character-Driven Genre Selection**: Your character choices determine the story type
- **Full RPG Mechanics**: D&D-style stats, skill checks, turn-based combat
- **Heavy Branching Narrative**: Choices matter structurally
- **Persistent Multiverse**: Past runs affect future playthroughs
- **Natural Language Input**: Type actions in addition to menu choices
- **Zero External Dependencies**: No API calls, runs entirely locally

---

## Quick Start

### 1. Install Python

Make sure you have **Python 3.10 or higher** installed:

```bash
python --version
```

### 2. Install Dependencies

Navigate to the project directory and install required packages:

```bash
cd "c:\Users\jmhog\Desktop\Multiverse Game"
pip install -r requirements.txt
```

### 3. Run the Game

Start the game server:

```bash
python main.py
```

### 4. Play

Open your web browser and navigate to:

```
http://localhost:5000
```

The game interface will load. Follow the on-screen prompts to:

1. Create a character
2. Select a story
3. Begin your adventure

---

## Project Structure

```
multiverse-rpg/
│
├── data/                          # Game data files
│   ├── stories/                   # Story YAML files
│   │   └── pirate_adventure.yaml
│   │
│   ├── characters/                # Character templates
│   │   ├── races.yaml
│   │   ├── classes.yaml
│   │   └── backgrounds.yaml
│   │
│   ├── items/                     # Item definitions
│   │   ├── weapons.yaml
│   │   ├── armor.yaml
│   │   └── consumables.yaml
│   │
│   └── multiverse.db              # SQLite database (created on first run)
│
├── engine/                        # Game engine modules
│   ├── __init__.py
│   ├── rpg_mechanics.py           # Dice, combat, skills
│   ├── story_engine.py            # Story loading, scene management
│   ├── action_parser.py           # Natural language processing
│   ├── character_manager.py       # Character creation, management
│   ├── multiverse_manager.py      # Persistence, world state
│   └── item_manager.py            # Inventory, equipment
│
├── ui/                            # User interface
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css
│   │   └── js/
│   │       └── game.js
│   │
│   └── templates/
│       ├── index.html
│       ├── character_creation.html
│       └── game_window.html
│
├── requirements.txt               # Python dependencies
├── main.py                        # Application entry point
└── README.md                      # This file
```

---

## Tech Stack

| Component | Technology | Why |
|-----------|------------|-----|
| Frontend | HTML/CSS/JavaScript | Universal, easy to prototype |
| Backend | Python 3.10+ | Clean, great libraries |
| Web Framework | Flask | Simple, lightweight |
| Database | SQLite | Zero-config, perfect for single-player |
| Story Format | YAML | Human-readable, easy to author |

---

## How to Play

### Character Creation

1. **Choose a Race**: Human, Half-Orc, Elf, Dwarf, etc.
2. **Choose a Class**: Fighter, Rogue, Swashbuckler, Netrunner, etc.
3. **Choose a Background**: Pirate, Soldier, Hacker, Scholar, etc.
4. **Name Your Character**

Your choices determine which stories are available to you.

### Gameplay

- **Menu Choices**: Click buttons to choose from available options
- **Natural Language**: Type actions like "I want to attack the guard" or "try to persuade them"
- **Skill Checks**: Roll d20 + modifiers vs. difficulty class
- **Combat**: Turn-based with attack rolls and damage
- **Inventory**: Use items, equip weapons and armor

### Story Structure

Each story has:
- **Act 1**: Introduction and hook (5-7 scenes)
- **Act 2**: Rising action with branching paths (10-15 scenes)
- **Act 3**: Climax and resolution (5-7 scenes)

Multiple endings based on your choices!

### Multiverse System

- Completed runs are saved to the database
- Major events affect future playthroughs
- Past characters can appear as NPCs
- World state persists (destroyed cities stay destroyed)
- Special stories unlock based on achievements

---

## Testing the System

Visit `http://localhost:5000/test` to run a system diagnostic that verifies:
- RPG engine (dice rolling)
- Character data loaded correctly
- Item database populated
- Multiverse database initialized

---

## Adding Content

### Creating a New Story

1. Create a new YAML file in `data/stories/`
2. Follow the structure in `pirate_adventure.yaml`
3. Define scenes with options and skill checks
4. Add multiverse integration points
5. Restart the server

### Adding Items

Edit the YAML files in `data/items/`:
- `weapons.yaml`: Melee and ranged weapons
- `armor.yaml`: Armor and shields
- `consumables.yaml`: Potions, food, special items

### Adding Character Options

Edit files in `data/characters/`:
- `races.yaml`: New playable races
- `classes.yaml`: New character classes
- `backgrounds.yaml`: New character backgrounds

---

## Development Roadmap

### Phase 1: Core Engine ✅ (Current)
- RPG mechanics system
- Story engine
- Character creation
- Basic UI

### Phase 2: Natural Language & Branching (Next)
- Enhanced input parsing
- Advanced story features
- Skill check integration

### Phase 3: Multiverse System
- Cross-run persistence
- Legacy characters
- Content unlocks

### Phase 4: Character System
- Inventory management
- Equipment bonuses
- Story matching algorithm

### Phase 5: Content Creation
- Complete 3 full stories
- Playtest and balance

### Phase 6: Expansion
- Add remaining 7 stories
- Multiverse connections
- Polish and launch

---

## API Endpoints

### Character

- `GET /character/create` - Character creation page
- `POST /character/create` - Create new character
- `GET /character/sheet` - Get current character data

### Story

- `GET /story/list` - Get available stories
- `POST /story/start/<story_id>` - Start a story

### Game

- `POST /game/action` - Process player action
- `GET /game` - Main game window

### Multiverse

- `GET /multiverse/stats` - Get statistics and run history

### Testing

- `GET /test` - System diagnostic

---

## Troubleshooting

### "Module not found" errors

Make sure you're in the correct directory and have installed dependencies:

```bash
cd "c:\Users\jmhog\Desktop\Multiverse Game"
pip install -r requirements.txt
```

### Database errors

Delete `data/multiverse.db` and restart - it will be recreated automatically.

### Port already in use

Change the port in `main.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Changed from 5000
```

### YAML parsing errors

Check your YAML files for:
- Correct indentation (use spaces, not tabs)
- Proper quote handling
- Valid structure

---

## Contributing

This is a personal project, but feel free to:

1. Fork the repository
2. Create new stories
3. Add character options
4. Submit pull requests

---

## License

This project is open source and available for personal use and modification.

---

## Credits

**Design & Development**: Based on the Multiverse RPG Design Document v1.0

**Inspiration**: Classic text adventures, D&D 5e, roguelikes, and multiverse fiction

---

## Next Steps

1. **Test the system**: Run `python main.py` and visit the `/test` endpoint
2. **Create a character**: Try different race/class combinations
3. **Play the pirate adventure**: Experience the story system
4. **Add content**: Create new stories, items, or character options
5. **Expand the multiverse**: Play multiple runs and see persistence in action

---

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the design document: `multiverse_rpg_design_doc.md`
3. Check the code comments for implementation details

---

**Happy adventuring across the multiverse!** 🌌
