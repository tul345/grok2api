(() => {
  console.log('[Roleplay] Script loaded, starting initialization...');
  
  const API_BASE = '/webui/api/roleplay';
  
  let characters = [];
  let config = null;
  let editingCharacter = null;

  console.log('[Roleplay] Looking for DOM elements...');
  const characterGrid = document.getElementById('characterGrid');
  const characterModal = document.getElementById('characterModal');
  const characterForm = document.getElementById('characterForm');
  const newCharacterBtn = document.getElementById('newCharacterBtn');
  const closeModalBtn = document.getElementById('closeModalBtn');
  const saveConfigBtn = document.getElementById('saveConfigBtn');
  const deleteCharacterBtn = document.getElementById('deleteCharacterBtn');
  
  console.log('[Roleplay] DOM elements found:', {
    characterGrid: !!characterGrid,
    characterModal: !!characterModal,
    characterForm: !!characterForm,
    newCharacterBtn: !!newCharacterBtn,
    closeModalBtn: !!closeModalBtn,
    saveConfigBtn: !!saveConfigBtn,
    deleteCharacterBtn: !!deleteCharacterBtn
  });
  
  const enableRoleplay = document.getElementById('enableRoleplay');
  const injectionPosition = document.getElementById('injectionPosition');
  const includeWorldInfo = document.getElementById('includeWorldInfo');
  const includeExampleDialogue = document.getElementById('includeExampleDialogue');
  const deepImmersionMode = document.getElementById('deepImmersionMode');
  const postHistoryReinforcement = document.getElementById('postHistoryReinforcement');

  function toast(message, type = 'info') {
    if (typeof showToast === 'function') showToast(message, type);
  }

  async function getAuthHeaders() {
    // Always return empty headers when webui_key is not configured
    return {};
  }

  async function loadCharacters() {
    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${API_BASE}/characters`, { headers });
      if (!response.ok) throw new Error('Failed to load characters');
      const data = await response.json();
      characters = data.characters || [];
      renderCharacters();
    } catch (error) {
      toast('加载角色卡失败: ' + error.message, 'error');
    }
  }

  async function loadConfig() {
    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${API_BASE}/config`, { headers });
      if (!response.ok) throw new Error('Failed to load config');
      config = await response.json();
      renderConfig();
    } catch (error) {
      toast('加载配置失败: ' + error.message, 'error');
    }
  }

  function renderConfig() {
    if (!config) return;
    enableRoleplay.checked = config.enabled || false;
    injectionPosition.value = config.injection_position || 'start';
    includeWorldInfo.checked = config.include_world_info !== false;
    includeExampleDialogue.checked = config.include_example_dialogue !== false; // Changed default to true
    if (deepImmersionMode) {
      deepImmersionMode.checked = config.deep_immersion_mode || false;
    }
    if (postHistoryReinforcement) {
      postHistoryReinforcement.checked = config.post_history_reinforcement !== false;
    }
  }

  function renderCharacters() {
    if (!characterGrid) return;
    
    if (!characters.length) {
      characterGrid.innerHTML = '<div class="char-empty">暂无角色卡，点击右上角新建一个吧！</div>';
      return;
    }

    characterGrid.innerHTML = characters.map(char => {
      const isActive = config && config.active_character_id === char.id;
      return `
        <div class="char-card ${isActive ? 'active' : ''}">
          <div class="char-name">${escapeHtml(char.name)}</div>
          <div class="char-desc">${escapeHtml(char.description || '暂无描述')}</div>
          <div class="char-actions">
            <button class="char-btn ${isActive ? 'char-btn-primary' : ''}" onclick="activateCharacter('${char.id}')">
              ${isActive ? '已激活' : '激活'}
            </button>
            ${isActive ? `<button class="char-btn" onclick="deactivateCharacter()">取消激活</button>` : ''}
            <button class="char-btn" onclick="editCharacter('${char.id}')">编辑</button>
          </div>
        </div>
      `;
    }).join('');
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  window.activateCharacter = async function(characterId) {
    try {
      const headers = await getAuthHeaders();
      config.active_character_id = characterId;
      config.enabled = true;
      
      const response = await fetch(`${API_BASE}/config`, {
        method: 'PUT',
        headers: {
          ...headers,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });

      if (!response.ok) throw new Error('Failed to activate character');
      
      await loadConfig();
      renderCharacters();
      toast('角色已激活', 'success');
    } catch (error) {
      toast('激活失败: ' + error.message, 'error');
    }
  };

  window.deactivateCharacter = async function() {
    try {
      const headers = await getAuthHeaders();
      config.active_character_id = '';

      const response = await fetch(`${API_BASE}/config`, {
        method: 'PUT',
        headers: {
          ...headers,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });

      if (!response.ok) throw new Error('Failed to deactivate character');

      await loadConfig();
      renderCharacters();
      toast('已取消激活角色', 'success');
    } catch (error) {
      toast('取消激活失败: ' + error.message, 'error');
    }
  };

  window.editCharacter = function(characterId) {
    const character = characters.find(c => c.id === characterId);
    if (!character) return;

    editingCharacter = character;
    document.getElementById('modalTitle').textContent = '编辑角色卡';
    document.getElementById('characterId').value = character.id;
    document.getElementById('characterName').value = character.name || '';
    document.getElementById('characterDescription').value = character.description || '';
    document.getElementById('characterPersonality').value = character.personality || '';
    document.getElementById('characterScenario').value = character.scenario || '';
    document.getElementById('characterFirstMessage').value = character.first_mes || '';
    document.getElementById('characterExampleDialogue').value = character.mes_example || '';
    document.getElementById('characterSystemPrompt').value = character.system_prompt || '';
    
    deleteCharacterBtn.style.display = 'block';
    characterModal.classList.add('active');
  };

  function openNewCharacterModal() {
    console.log('[Roleplay] openNewCharacterModal called');
    editingCharacter = null;
    document.getElementById('modalTitle').textContent = '新建角色卡';
    characterForm.reset();
    document.getElementById('characterId').value = `char_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
    deleteCharacterBtn.style.display = 'none';
    characterModal.classList.add('active');
    
    // Force display with inline styles as backup
    characterModal.style.display = 'flex';
    characterModal.style.opacity = '1';
    characterModal.style.pointerEvents = 'auto';
    
    console.log('[Roleplay] Modal should now be visible, classList:', characterModal.classList.toString());
    console.log('[Roleplay] Modal display style:', window.getComputedStyle(characterModal).display);
    console.log('[Roleplay] Modal z-index:', window.getComputedStyle(characterModal).zIndex);
    console.log('[Roleplay] Modal position:', window.getComputedStyle(characterModal).position);
    console.log('[Roleplay] Modal visibility:', window.getComputedStyle(characterModal).visibility);
    console.log('[Roleplay] Modal opacity:', window.getComputedStyle(characterModal).opacity);
    console.log('[Roleplay] Modal inset:', {
      top: window.getComputedStyle(characterModal).top,
      right: window.getComputedStyle(characterModal).right,
      bottom: window.getComputedStyle(characterModal).bottom,
      left: window.getComputedStyle(characterModal).left
    });
    
    // Force a reflow
    characterModal.offsetHeight;
    
    console.log('[Roleplay] Modal element:', characterModal);
    console.log('[Roleplay] Modal parent:', characterModal.parentElement);
  }

  function closeModal() {
    characterModal.classList.remove('active');
    // Also remove inline styles
    characterModal.style.display = '';
    characterModal.style.opacity = '';
    characterModal.style.pointerEvents = '';
    characterForm.reset();
    editingCharacter = null;
    console.log('[Roleplay] Modal closed');
  }

  async function saveCharacter(e) {
    e.preventDefault();

    const characterData = {
      id: document.getElementById('characterId').value,
      name: document.getElementById('characterName').value.trim(),
      description: document.getElementById('characterDescription').value.trim(),
      personality: document.getElementById('characterPersonality').value.trim(),
      scenario: document.getElementById('characterScenario').value.trim(),
      first_mes: document.getElementById('characterFirstMessage').value.trim(),
      mes_example: document.getElementById('characterExampleDialogue').value.trim(),
      system_prompt: document.getElementById('characterSystemPrompt').value.trim(),
      world_info: editingCharacter ? editingCharacter.world_info : [],
      enabled: true,
    };

    if (!characterData.name) {
      toast('请输入角色名称', 'error');
      return;
    }

    try {
      const headers = await getAuthHeaders();
      const method = editingCharacter ? 'PUT' : 'POST';
      const url = editingCharacter 
        ? `${API_BASE}/characters/${characterData.id}`
        : `${API_BASE}/characters`;

      const response = await fetch(url, {
        method,
        headers: {
          ...headers,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(characterData),
      });

      if (!response.ok) throw new Error('Failed to save character');

      toast('角色卡保存成功', 'success');
      closeModal();
      await loadCharacters();
    } catch (error) {
      toast('保存失败: ' + error.message, 'error');
    }
  }

  async function deleteCharacter() {
    if (!editingCharacter) return;
    if (!confirm(`确定要删除角色 "${editingCharacter.name}" 吗？`)) return;

    try {
      const isDeletingActiveCharacter = config && config.active_character_id === editingCharacter.id;

      const headers = await getAuthHeaders();
      const response = await fetch(`${API_BASE}/characters/${editingCharacter.id}`, {
        method: 'DELETE',
        headers,
      });

      if (!response.ok) throw new Error('Failed to delete character');

      if (isDeletingActiveCharacter) {
        config.active_character_id = '';
        const configResponse = await fetch(`${API_BASE}/config`, {
          method: 'PUT',
          headers: {
            ...headers,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(config),
        });

        if (!configResponse.ok) {
          throw new Error('Character deleted but failed to clear active state');
        }
      }

      toast('角色卡已删除', 'success');
      closeModal();
      await Promise.all([loadConfig(), loadCharacters()]);
    } catch (error) {
      toast('删除失败: ' + error.message, 'error');
    }
  }

  async function saveConfig() {
    try {
      const headers = await getAuthHeaders();
      config.enabled = enableRoleplay.checked;
      config.injection_position = injectionPosition.value;
      config.include_world_info = includeWorldInfo.checked;
      config.include_example_dialogue = includeExampleDialogue.checked;
      if (deepImmersionMode) {
        config.deep_immersion_mode = deepImmersionMode.checked;
      }
      if (postHistoryReinforcement) {
        config.post_history_reinforcement = postHistoryReinforcement.checked;
      }

      const response = await fetch(`${API_BASE}/config`, {
        method: 'PUT',
        headers: {
          ...headers,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });

      if (!response.ok) throw new Error('Failed to save config');

      toast('配置已保存', 'success');
      await loadConfig();
    } catch (error) {
      toast('保存配置失败: ' + error.message, 'error');
    }
  }

  // Event listeners
  function setupEventListeners() {
    console.log('[Roleplay] Setting up event listeners...');
    
    if (!newCharacterBtn) {
      console.error('[Roleplay] ERROR: newCharacterBtn not found!');
      return;
    }
    
    console.log('[Roleplay] newCharacterBtn found:', newCharacterBtn);
    console.log('[Roleplay] newCharacterBtn id:', newCharacterBtn.id);
    console.log('[Roleplay] newCharacterBtn class:', newCharacterBtn.className);
    
    newCharacterBtn.addEventListener('click', (e) => {
      console.log('[Roleplay] ===== NEW CHARACTER BUTTON CLICKED =====');
      console.log('[Roleplay] Event:', e);
      console.log('[Roleplay] Event target:', e.target);
      console.log('[Roleplay] Event currentTarget:', e.currentTarget);
      e.preventDefault();
      e.stopPropagation();
      openNewCharacterModal();
    });
    
    console.log('[Roleplay] Event listener attached to newCharacterBtn');
    
    if (closeModalBtn) {
      closeModalBtn.addEventListener('click', closeModal);
      console.log('[Roleplay] Event listener attached to closeModalBtn');
    }
    
    if (characterForm) {
      characterForm.addEventListener('submit', saveCharacter);
      console.log('[Roleplay] Event listener attached to characterForm');
    }
    
    if (deleteCharacterBtn) {
      deleteCharacterBtn.addEventListener('click', deleteCharacter);
      console.log('[Roleplay] Event listener attached to deleteCharacterBtn');
    }
    
    if (saveConfigBtn) {
      saveConfigBtn.addEventListener('click', saveConfig);
      console.log('[Roleplay] Event listener attached to saveConfigBtn');
    }

    if (characterModal) {
      characterModal.addEventListener('click', (e) => {
        if (e.target === characterModal) closeModal();
      });
      console.log('[Roleplay] Event listener attached to characterModal');
    }
    
    console.log('[Roleplay] All event listeners set up successfully');
  }

  // Initialize
  async function init() {
    console.log('[Roleplay] ===== INITIALIZATION STARTED =====');
    console.log('[Roleplay] Document readyState:', document.readyState);
    console.log('[Roleplay] Current URL:', window.location.href);
    
    setupEventListeners();
    
    console.log('[Roleplay] Loading config and characters...');
    // Note: webui_key can be empty if not configured, which is allowed
    try {
      await Promise.all([loadConfig(), loadCharacters()]);
      console.log('[Roleplay] ===== INITIALIZATION COMPLETED =====');
    } catch (error) {
      console.error('[Roleplay] Initialization error:', error);
    }
  }

  // Wait for DOM to be fully loaded
  console.log('[Roleplay] Checking document readyState:', document.readyState);
  if (document.readyState === 'loading') {
    console.log('[Roleplay] Document still loading, waiting for DOMContentLoaded...');
    document.addEventListener('DOMContentLoaded', () => {
      console.log('[Roleplay] DOMContentLoaded event fired');
      init();
    });
  } else {
    console.log('[Roleplay] Document already loaded, initializing immediately');
    init();
  }
})();
