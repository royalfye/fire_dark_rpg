# 🔥 fire_dark_rpg

Um RPG 2D em estilo **pixel art** desenvolvido em **Python/Pygame**.  
O projeto mistura mecânicas clássicas de combate, movimentação livre e IA inimiga simples com patrulha/perseguição.

---

## 🚀 Tecnologias Utilizadas
- **Python 3.13.7**
- **Pygame 2.6.1** (loop principal, renderização, lógica do jogo)
- **Pillow 11.0.0** (geração de sprites/assets)

---

## 📂 Estrutura de Pastas
```
fire_dark_rpg/
│── README.md # Documentação do projeto
│── requirements.txt # Dependências do projeto
│
├── assets/ # Recursos do jogo (arte, fontes, sons)
│ ├── fonts/
│ │ └── pixel_font.ttf
│ │
│ ├── images/
│ │ ├── background/ # (vazio por enquanto)
│ │ ├── sprites/
│ │ │ ├── firefighter.png
│ │ │ ├── firefighter_attack_sheet.png
│ │ │ ├── firefighter_sheet.png
│ │ │ └── rat_sheet.png
│ │ ├── tiles/
│ │ │ ├── burned_tile.png
│ │ │ ├── floor_tile.png
│ │ │ └── metal_tile.png
│ │ └── ui/
│ │ ├── fire_icon.png
│ │ └── water_icon.png
│ │
│ └── sounds/ # (vazio por enquanto)
│
├── src/ # Código-fonte principal
│ │── main.py # Ponto de entrada – loop principal
│ │── settings.py # Constantes e configurações globais
│ │── game_states.py # Gerenciamento de estados do jogo (menu, game, etc.)
│ │
│ ├── entities/
│ │ ├── character.py # Classe-base para Player e Inimigos
│ │ ├── player.py # Jogador (movimento, ataque, animação, hitbox)
│ │ └── enemy.py # Enemy, RatEnemy e EnemyManager
│ │
│ ├── screens/
│ │ ├── game_screen.py # Lógica e renderização da tela principal do jogo
│ │ └── main_menu.py # Tela de menu inicial
│ │
│ └── world/
│ └── level.py # Mapa e colisões
│
└── tools/ # Scripts utilitários
├── generate_assets.py # Geração de sprites/assets extras
└── generate_rat.py # Script para gerar spritesheet do rato
```

---

## 🎮 Funcionalidades Implementadas 0.1
- **Player**:
  - Movimento (WASD / setas)
  - Ataque (barra de espaço)
  - Animação de movimento e ataque
  - Barra de HP
- **Inimigos (Ratos)**:
  - Herdam de `Character` (HP, dano, velocidade)
  - **IA básica**: perseguição dentro de raio + patrulha aleatória
  - Levam dano do ataque do player
- **Combate**:
  - Hitbox de ataque vs inimigos
  - Inimigos perdem vida ao serem atingidos
- **EnemyManager**:
  - Spawna inimigos
  - Atualiza e desenha todos
  - Remove inimigos derrotados
- **Engine de Loop**:
  - Controlado por `pygame.time.Clock().tick(60)` (FPS fixo)
  - Cálculo de `dt` para movimentos suavizados


## 🚀 Funcionalidades Implementadas 0.2

- **Player**
  - Movimento e colisão contra paredes e limites da tela.
  - Sistema de ataque corpo-a-corpo com hitbox direcional.
  - Vida do jogador com barra de HP.
  - Agora colide corretamente contra inimigos (não atravessa).

- **Inimigos (Ratos)**
  - Animação de movimento com spritesheet.
  - AI com comportamento de:
    - Patrulha aleatória quando o jogador não está próximo.
    - Perseguição ao jogador dentro do raio de aggro.
    - Parada ao alcançar distância de ataque (`ATTACK_RANGE`).
  - Colisão contra paredes e estruturas.
  - Colisão contra o jogador:
    - Não entram dentro do player.
    - Impedem passagem, mas com **tolerância ajustável** (hitbox reduzida usando `get_block_rect`).
    - Se encurralarem o player, ele não escapa atravessando.
  - Barra de HP sobre o inimigo.

- **Sistema de Colisão**
  - Player respeita tanto estruturas quanto inimigos.
  - Ajuste contra inimigos com **hitbox menor que a sprite (default 22x22)** para dar “folga” lateral.
  - Correções contra **bugs de teleporte** quando o player estava prensado entre rato e parede.

---

### 📐 Resolução e Escala
- **Tamanho base dos sprites:** 32x32 pixels.
- **Tiles de mapa:** 32x32 pixels.
- **Escala no jogo:** nunca redimensionar de forma não proporcional.  
- **UI/HUD:** usar múltiplos de 8px para manter alinhamento em baixa resolução.  

### 🧑‍🤝‍🧑 Personagens e Inimigos
- **Player**:
  - Spritesheet de movimento: 3 frames por direção (cima, baixo, esquerda, direita).
  - Spritesheet de ataque: 3 frames por direção.
  - Posição do pivô: no centro do pé do personagem (para alinhar com o chão).
- **Inimigos**:
  - Spritesheet 32x32 por frame.
  - 3 frames de animação de caminhada por direção.
  - Cores distintas para diferenciar facilmente cada tipo de inimigo.
  - Para ratos (`RatEnemy`): hitbox de colisão **menor (22x22 px)**, mas sprite permanece com 32x32 px.

### 🌍 Tilesets (Mapas)
- **Tamanho fixo:** 32x32 px.
- **Paleta de cores:** 16–32 cores controladas para cada tileset (evitar saturação).
- **Paredes/estruturas sólidas:** precisam ter áreas claras de colisão visível.
- Evitar excesso de detalhe que prejudique leitura do cenário em movimento.

### ✨ Efeitos (FX)
- Fogo, magia, impacto: devem usar transparência (canal alpha).
- Manter animações curtas (3 a 5 frames, ciclo de 120 ms).
- Tamanho máximo: 32x32 px por frame (exceto magias especiais).

### 🖼️ Paleta e Estilo
- **Estilo:** pixel art low-res inspirado em SNES/16-bit.
- **Paleta:** preferir cores menos saturadas para cenários, mais saturadas para personagens e interativos.
- **Sombras:** suaves (~30% de opacidade) para dar profundidade em chars e NPCs.

---

## 🛠️ Como Rodar o Jogo
1. Clone o repositório:
   ```bash
   git clone https://github.com/seu-usuario/fire_dark_rpg.git
   cd fire_dark_rpg/src
   ```
2. Instale as dependências:
   ```bash
   pip install pygame pillow
   ```
3. Execute:
   ```bash
   python main.py
   ```

---

## 🎨 Assets
- **Player**: Spritesheets (idle, movimento, ataque)
- **Inimigo (Rato)**: Spritesheet gerado via `tools/generate_rat.py`
- Todos os sprites são no estilo retro/pixel art

---

## 📖 Notas
Este README também serve como **documento de referência** para continuar o desenvolvimento ou contextualizar a IA em novas conversas.

---
## 🔄 Changelog
- **v0.2.1** - Teste de commit via VS Code