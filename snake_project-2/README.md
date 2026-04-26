# Snake Game OOP Coursework Report

**Autorius:** Vakaris Jatkauskas 
**Grupė:** EDIF25/2 
**Data:** 2026

---

## Turinys

1. [Įvadas](#1-įvadas)
2. [Analizė ir realizacija](#2-analizė-ir-realizacija)
3. [Rezultatai ir išvados](#3-rezultatai-ir-išvados)
4. [Šaltiniai](#4-šaltiniai)

---

## 1. Įvadas

### Kas yra ši programa?

Šis projektas yra klasikinis **Snake** žaidimas, realizuotas Python kalba terminalo režimu (be grafinės sąsajos). Žaidėjas valdo gyvatę, kuri juda lentoje jos tikslas yra surinkti kuo daugiau maisto ir išvengti sienų bei savęs.

Projekto tikslas pritaikyti objektinio programavimo (OOP) principus ir dizaino šablonus realiame žaidimo projekte.

### Kaip paleisti programą?

**Reikalavimai:** Python 3.8+

```bash
# 1. Klonuoti repozitoriją
git clone https://github.com/[vartotojas]/snake-game.git
cd snake-game

# 2. Paleisti žaidimą
python main.py
```

> Jokių papildomų bibliotekų nereikia naudojamos tik standartinės Python bibliotekos (`json`, `os`, `threading`, `abc`, `enum`).

### Kaip naudotis programa?

Paleidus `main.py`, pasirodo pagrindinis meniu:

```

 SNAKE GAME 

 [1] Play
 [2] Leaderboard
 [3] Quit

```

Žaidimo valdymas:

| Klavišas | Veiksmas |
|----------|---------------|
| `W` | Judėti aukštyn |
| `S` | Judėti žemyn |
| `A` | Judėti kairėn |
| `D` | Judėti dešinėn |
| `Q` | Išeiti iš žaidimo |

- `*` paprastas maistas (1 taškas)
- `$` bonusinis maistas (3 taškai, pasirodo retai ir išnyksta po 8 sek.)

Žaidimo pabaigoje rezultatas išsaugomas į `scores.json` failą.

---

## 2. Analizė ir realizacija

### 2.1 Projekto struktūra

```
snake-game/
 main.py Pagrindinis įvesties taškas, meniu
 game.py Visos žaidimo klasės
 storage.py JSON skaitymas/rašymas
 test_snake.py Vienetų testai
 scores.json Automatiškai sukuriamas rezultatų failas
```

---

### 2.2 Keturi OOP principai

#### Abstrakcija (Abstraction)

Abstrakcija leidžia paslėpti realizacijos detales ir eksponuoti tik svarbią sąsają. Projekte naudojamos dvi abstrakčios klasės (ABC Abstract Base Class).

**`GameObject`** bendra bazė visiems žaidimo objektams:

```python
from abc import ABC, abstractmethod

class GameObject(ABC):
 def __init__(self, x: int, y: int):
 self._x = x
 self._y = y

 @abstractmethod
 def render(self) -> str:
 """Grąžina simbolį, vaizduojantį objektą."""
 pass

 @abstractmethod
 def update(self):
 """Atnaujina objekto būseną."""
 pass
```

**`Renderer`** abstraktus vaizduotojas:

```python
class Renderer(ABC):
 @abstractmethod
 def draw(self, board: Board, score: int, high_score: int):
 pass
```

Konkretus `TerminalRenderer` realizuoja šią sąsają, atspausdindamas lentos būseną terminale. Jei ateityje reikėtų grafinės sąsajos, pakaktų sukurti `GraphicalRenderer(Renderer)` likusio kodo keisti nereikėtų.

---

#### Inkapsuliacija (Encapsulation)

Inkapsuliacija slepia vidinę objekto būseną ir leidžia pasiekti duomenis tik per kontroliuojamą sąsają.

Klasėje `Snake` visi atributai yra privatūs (dvigubas apatinis brūkšnys `__`):

```python
class Snake(GameObject):
 def __init__(self, start_x: int, start_y: int):
 super().__init__(start_x, start_y)
 self.__segments = [...] # privatus
 self.__direction = Direction.RIGHT # privatus
 self.__alive = True # privatus

 @property
 def alive(self) -> bool:
 return self.__alive # tik skaitymas iš išorės

 @property
 def head(self) -> Segment:
 return self.__segments[0] # tik skaitymas
```

Kryptis keičiama tik per `set_direction()` metodą, kuris tikrina, ar naujos krypties nevalia (negali apsisukt 180):

```python
def set_direction(self, new_dir: Direction):
 opposites = {
 Direction.UP: Direction.DOWN,
 Direction.DOWN: Direction.UP,
 Direction.LEFT: Direction.RIGHT,
 Direction.RIGHT: Direction.LEFT,
 }
 if new_dir != opposites.get(self.__direction):
 self.__next_direction = new_dir
```

`BonusFood` klasėje `__spawn_time` yra privataus lygio išorė negali pakeisti atsiradimo laiko:

```python
class BonusFood(Food):
 def __init__(self, x: int, y: int):
 super().__init__(x, y)
 self.__spawn_time = time.time() # privatus
 self.__lifetime = 8.0

 def is_expired(self) -> bool:
 return (time.time() - self.__spawn_time) > self.__lifetime
```

---

#### Paveldėjimas (Inheritance)

Paveldėjimas leidžia perduoti elgseną iš tėvinės klasės į vaikinius.

Hierarchija:

```
GameObject (ABC)
 Snake
 Food
 BonusFood

Renderer (ABC)
 TerminalRenderer
```

`Food` paveldi iš `GameObject` ir realizuoja abstrakčius metodus. `BonusFood` paveldi iš `Food` ir papildo elgseną (daugiau taškų, galiojimo laikas):

```python
class Food(GameObject):
 SYMBOL = "*"

 def render(self) -> str:
 return self.SYMBOL

 def update(self):
 pass # Maistas nejuda

 def get_points(self) -> int:
 return 1


class BonusFood(Food):
 SYMBOL = "$"

 def get_points(self) -> int:
 return 3 # Daugiau taškų nei paprastas maistas

 def is_expired(self) -> bool:
 return (time.time() - self.__spawn_time) > self.__lifetime
```

`BonusFood` perrašo (`override`) `get_points()` metodą tai tiesioginis paveldėjimo panaudojimas.

---

#### Polimorfizmas (Polymorphism)

Polimorfizmas leidžia vienodai tvarkyti skirtingų tipų objektus per bendrą sąsają.

`render()` metodas kiekvienoje klasėje grąžina skirtingą simbolį, bet iš išorės kviečiamas vienodai:

```python
food = Food(5, 5)
bonus = BonusFood(7, 3)

objects = [food, bonus]
for obj in objects:
 print(obj.render()) # "*" arba "$" polimorfizmas veikia
```

`Board.render()` metode naudojamas `food.render()` nesvarbu, ar tai `Food`, ar `BonusFood`:

```python
if self.__food:
 grid[(self.__food.x, self.__food.y)] = self.__food.render()

if self.__bonus_food:
 grid[(self.__bonus_food.x, self.__bonus_food.y)] = self.__bonus_food.render()
```

Analogiškai `Renderer` polimorfizmas: `TerminalRenderer.draw()` turi tą pačią sąsają kaip bet kuris kitas galimas vaizduotojas.

---

### 2.3 Dizaino šablonas Singleton

**Singleton** šablonas užtikrina, kad klasė turės tik **vieną egzempliorių** visoje programoje.

`ScoreManager` naudoja Singleton, nes rezultatų valdymui turi egzistuoti tik vienas centrinis objektas kad iš bet kurios programos dalies galima būtų pasiekti tą patį rezultatą:

```python
class ScoreManager:
 _instance = None

 def __new__(cls):
 if cls._instance is None:
 cls._instance = super().__new__(cls)
 cls._instance.__score = 0
 return cls._instance

 def add(self, points: int):
 self.__score += points

 def reset(self):
 self.__score = 0

 def get(self) -> int:
 return self.__score
```

Tikrinimas (iš testų):

```python
s1 = ScoreManager()
s2 = ScoreManager()
assert s1 is s2 # True tas pats objektas
```

**Kodėl Singleton, o ne Factory ar Observer?**

- **Factory Method** tiktų, jei reikėtų sukurti įvairias `Food` ar `Snake` rūšis pagal kontekstą bet mūsų atveju objektai kuriami tiesiogiai ir jų tipai žinomi iš anksto.
- **Observer** tiktų, jei daugelis komponentų turėtų reaguoti į įvykius (pvz., UI atnaujinimas) mūsų žaidime atnaujinimas vyksta per pagrindinę kilpą, ne per įvykius.
- **Singleton** yra natūrali pasekmė to, kad rezultatų valdymas yra globalus, unikalus ir turi išlikti nuoseklus per visą žaidimo sesiją.

---

### 2.4 Kompozicija ir agregacija

#### Kompozicija (Composition)

`Snake` yra **sudarytas iš** `Segment` objektų. Segmentai gyvuoja tik kol gyvuoja `Snake` tai kompozicija:

```python
class Snake(GameObject):
 def __init__(self, start_x: int, start_y: int):
 super().__init__(start_x, start_y)
 # Kompozicija: Snake sukuria ir valdo segmentus
 self.__segments = [
 Segment(start_x, start_y),
 Segment(start_x - 1, start_y),
 Segment(start_x - 2, start_y),
 ]
```

Sunaikinus `Snake` objektą, visi `Segment` objektai taip pat sunaikinami.

#### Agregacija (Aggregation)

`Board` **agreguoja** `Snake` ir `Food` jis tik laiko nuorodas į juos, bet nesukuria ir nekontroliuoja jų gyvavimo ciklo:

```python
class Board:
 def __init__(self, width: int, height: int):
 self.__snake: Snake = None # Agregacija: tik nuoroda
 self.__food: Food = None # Agregacija: tik nuoroda

 def set_snake(self, snake: Snake):
 self.__snake = snake # Snake sukurtas išorėje
```

`GameController` sukuria `Snake` ir `Food` objektus ir perduoda juos `Board` taigi `Board` yra tik valdytojas, ne savininkas.

---

### 2.5 Failų skaitymas ir rašymas

Rezultatai saugomi `scores.json` faile. Modulis `storage.py` realizuoja skaitymo ir rašymo funkcijas:

```python
def save_score(player: str, score: int):
 scores = load_scores()
 entry = {
 "player": player,
 "score": score,
 "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
 }
 scores.append(entry)
 scores.sort(key=lambda e: e["score"], reverse=True)
 with open(SCORES_FILE, "w", encoding="utf-8") as f:
 json.dump(scores, f, indent=2, ensure_ascii=False)
```

Rezultatų failo pavyzdys:

```json
[
 {
 "player": "Jonas",
 "score": 15,
 "date": "2026-04-20 14:32"
 },
 {
 "player": "Petras",
 "score": 8,
 "date": "2026-04-19 11:05"
 }
]
```

Skaitymas vykdomas kiekvieną kartą prieš išsaugant taip išvengiama duomenų praradimo, jei failas jau egzistuoja.

---

### 2.6 Testavimas

Vienetų testai rašyti naudojant `unittest` karkasą. Testuojamos pagrindinės klasės:

```
TestSegment pozicijos tikrinimas
TestSnake judėjimas, augimas, kolizija, kryptis
TestFood taškai, simboliai, galiojimas
TestScoreManager Singleton, taškų pridėjimas, atstatymas
TestBoard sienų aptikimas, maisto valdymas
```

Paleidimas:

```bash
python -m unittest test_snake.py -v
```

Rezultatas: **26 testai, visi praeina** (`OK`).

Testų pavyzdys:

```python
def test_set_direction_ignores_opposite(self):
 """Gyvatė, judanti į dešinę, negali iš karto pasukti kairėn."""
 self.snake.set_direction(Direction.LEFT)
 self.snake.update()
 self.assertEqual(self.snake.direction, Direction.RIGHT)

def test_singleton(self):
 s1 = ScoreManager()
 s2 = ScoreManager()
 self.assertIs(s1, s2)
```

---

## 3. Rezultatai ir išvados

### Rezultatai

- Žaidimas sėkmingai realizuotas terminalo režimu be jokių išorinių bibliotekų, naudojant tik standartines Python priemones.
- Visi keturi OOP principai (abstrakcija, inkapsuliacija, paveldėjimas, polimorfizmas) pritaikyti konkrečiuose klasių sprendimuose ir logiškai dera tarpusavyje.
- Singleton dizaino šablonas užtikrina, kad rezultatų valdymo objektas yra unikalus ir nuoseklus per visą žaidimo sesiją.
- Kompozicija (`Snake``Segment`) ir agregacija (`Board``Snake`, `Food`) teisingai atspindi objektų tarpusavio santykius pagal jų gyvavimo ciklą.
- 26 vienetų testai aptaria visas pagrindines klasių funkcijas ir praeina be klaidų.

### Išvados

Projektas parodė, kaip OOP principai padeda struktūrizuoti žaidimo logiką: kiekviena klasė atsakinga už vieną aiškią sritį (`Snake` judėjimas, `Board` erdvė, `ScoreManager` rezultatai). Tai palengvina kodo skaitomumą ir plėtimą.

**Ateities perspektyvos:**

- Pridėti grafinę sąsają naudojant `pygame` pakaktų sukurti naują `GraphicalRenderer(Renderer)` klasę.
- Papildyti `Food` hierarchiją naujomis maisto rūšimis (greičio keitimas, sienų praleidimas ir kt.) naudojant Factory Method šabloną.
- Įgyvendinti daugelio žaidėjų (multiplayer) režimą tinklu.
- Pridėti sunkumo lygius, keičiant judėjimo greitį.

---

## 4. Šaltiniai

- [Python ABC dokumentacija](https://docs.python.org/3/library/abc.html)
- [Python unittest dokumentacija](https://docs.python.org/3/library/unittest.html)
- [PEP 8 Python kodo stilius](https://peps.python.org/pep-0008/)
- [Markdown sintaksė](https://www.markdownguide.org/basic-syntax/)
- [Dizaino šablonai Python](https://refactoring.guru/design-patterns/python)
- [JSON modulis Python](https://docs.python.org/3/library/json.html)
