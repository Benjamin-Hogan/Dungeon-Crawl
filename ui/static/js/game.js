// Multiverse RPG - Game Client JavaScript

let gameState = {
    character: null,
    currentScene: null,
    storyId: null
};

// Load character on page load
window.addEventListener('DOMContentLoaded', async () => {
    await loadCharacter();
    await loadStoryList();
});

async function loadCharacter() {
    try {
        const response = await fetch('/character/sheet');
        const data = await response.json();

        if (data.success) {
            gameState.character = data.character;
            updateCharacterDisplay();
        } else {
            addMessage('No character found. Please create a character first.');
            setTimeout(() => {
                window.location.href = '/character/create';
            }, 2000);
        }
    } catch (error) {
        addMessage('Error loading character: ' + error.message);
    }
}

async function loadStoryList() {
    try {
        const response = await fetch('/story/list');
        const data = await response.json();

        if (data.success && data.stories.length > 0) {
            showStorySelection(data.stories);
        } else {
            addMessage('No stories available.');
        }
    } catch (error) {
        addMessage('Error loading stories: ' + error.message);
    }
}

function showStorySelection(stories) {
    const sceneTitle = document.getElementById('scene-title');
    const sceneText = document.getElementById('scene-text');
    const optionsContainer = document.getElementById('options-container');

    sceneTitle.textContent = 'SELECT YOUR STORY';
    sceneText.textContent = 'Your character calls to these adventures. Choose your fate:';

    optionsContainer.innerHTML = '';

    stories.forEach(story => {
        const button = document.createElement('button');
        button.className = 'option-button';
        button.textContent = `${story.title} (${story.genre}) - ${story.estimated_length}`;
        button.onclick = () => startStory(story.id);
        optionsContainer.appendChild(button);
    });
}

async function startStory(storyId) {
    try {
        const response = await fetch(`/story/start/${storyId}`, {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            gameState.currentScene = data.scene;
            gameState.storyId = storyId;
            displayScene(data.scene);
            addMessage(`Started: ${data.scene.title}`);
        } else {
            addMessage('Error starting story: ' + data.error);
        }
    } catch (error) {
        addMessage('Error: ' + error.message);
    }
}

function displayScene(scene) {
    const sceneTitle = document.getElementById('scene-title');
    const sceneText = document.getElementById('scene-text');
    const optionsContainer = document.getElementById('options-container');

    sceneTitle.textContent = scene.title;
    sceneText.textContent = scene.text;

    // Display multiverse references if any
    if (scene.multiverse_text && scene.multiverse_text.length > 0) {
        sceneText.textContent += '\n\n' + scene.multiverse_text.join('\n\n');
    }

    // Display options
    optionsContainer.innerHTML = '';

    const options = scene.available_options || scene.options || [];

    options.forEach(option => {
        const button = document.createElement('button');
        button.className = 'option-button';

        let buttonText = option.text;

        // Show cost if any
        if (option.cost && option.cost.gold) {
            buttonText += ` [Cost: ${option.cost.gold} gold]`;
        }

        // Show skill check if any
        if (option.skill_check) {
            const skills = option.skill_check.skills.join(' or ');
            buttonText += ` [${skills} check]`;
        }

        button.textContent = buttonText;
        button.onclick = () => chooseOption(option.id);
        optionsContainer.appendChild(button);
    });
}

async function chooseOption(optionId) {
    try {
        const response = await fetch('/game/action', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                action_type: 'choice',
                choice_id: optionId
            })
        });

        const data = await response.json();

        if (data.success) {
            if (data.next_scene) {
                gameState.currentScene = data.next_scene;
                displayScene(data.next_scene);
            } else if (data.story_complete) {
                addMessage('Story complete!');
                // Handle story completion
            }
        } else {
            addMessage('Error: ' + data.error);
        }
    } catch (error) {
        addMessage('Error: ' + error.message);
    }
}

async function submitAction() {
    const input = document.getElementById('player-input');
    const text = input.value.trim();

    if (!text) return;

    addMessage(`> ${text}`);
    input.value = '';

    try {
        const response = await fetch('/game/action', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                action_type: 'natural_language',
                text: text
            })
        });

        const data = await response.json();

        if (data.action_type === 'skill_check') {
            const result = data.result;
            const message = `${result.skill.toUpperCase()} CHECK: Rolled ${result.roll} + ${result.modifier} = ${result.total} vs DC ${result.dc} - ${result.success ? 'SUCCESS!' : 'FAILURE'}`;
            addMessage(message);

            if (result.critical_success) {
                addMessage('CRITICAL SUCCESS!');
            } else if (result.critical_failure) {
                addMessage('CRITICAL FAILURE!');
            }
        } else if (data.action_type === 'unclear') {
            addMessage("I didn't understand that. Try choosing from the menu or be more specific.");

            if (data.suggestions) {
                data.suggestions.forEach(suggestion => {
                    addMessage(suggestion);
                });
            }
        } else {
            addMessage(JSON.stringify(data));
        }
    } catch (error) {
        addMessage('Error: ' + error.message);
    }
}

function updateCharacterDisplay() {
    const char = gameState.character;

    if (!char) return;

    // Basic info
    document.getElementById('char-name').textContent = char.name.toUpperCase();
    document.getElementById('char-race-class').textContent = `${char.race} ${char.class}`;

    // Vitals
    document.getElementById('char-hp').textContent = char.combat.hp;
    document.getElementById('char-max-hp').textContent = char.combat.max_hp;
    document.getElementById('char-ac').textContent = char.combat.ac;

    // Stats
    const statsDiv = document.getElementById('char-stats');
    statsDiv.innerHTML = '';

    for (const [stat, value] of Object.entries(char.stats)) {
        const modifier = Math.floor((value - 10) / 2);
        const p = document.createElement('p');
        p.textContent = `${stat.substring(0, 3).toUpperCase()}: ${value} (${modifier >= 0 ? '+' : ''}${modifier})`;
        statsDiv.appendChild(p);
    }

    // Equipment
    const equipDiv = document.getElementById('char-equipment');
    equipDiv.innerHTML = '';

    const equippedItems = char.inventory.filter(item => item.equipped);
    equippedItems.forEach(item => {
        const p = document.createElement('p');
        p.textContent = `• ${item.item}`;
        equipDiv.appendChild(p);
    });

    // Gold
    document.getElementById('char-gold').textContent = `${char.currency.gold} gold`;
}

function addMessage(message) {
    const log = document.getElementById('message-log');
    const p = document.createElement('p');
    p.textContent = message;
    log.appendChild(p);

    // Scroll to bottom
    log.scrollTop = log.scrollHeight;
}

// Allow Enter key to submit action
document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('player-input');
    if (input) {
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                submitAction();
            }
        });
    }
});
