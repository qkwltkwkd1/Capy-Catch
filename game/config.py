# LCD 화면 크기
SIZE = 240

# 배경 테마 설정
THEMES = [
    {
        "name": "GRASS",
        "filename": "grass.jpg"
    },
    {
        "name": "DESERT",
        "filename": "sand.jpg"
    },
    {
        "name": "RIVER",
        "filename": "water.jpg"
    },
    {
        "name": "WINTER",
        "filename": "winter.jpg"
    }
]

# 레벨별 제한시간 (초)
LEVEL_TIME = 30

# 레벨 클리어 화면 유지시간 (초)
TRANSITION_TIME = 2

# 다음 카피바라 등장까지 대기시간 (초)
SPAWN_DELAY = 0.5

# 산신령 카피바라 시간 정지 효과 (초)
TIME_STOP_DURATION = 3

# 폭탄 연기 효과 유지시간 (초)
SMOKE_DURATION = 2

# 카피바라 종류별 점수
NORMAL_SCORE = 10
BRONZE_SCORE = 30
GOLD_SCORE = 100
BOMB_SCORE = -10

# 보너스 점수 획득에 필요한 연속 성공 횟수
BRONZE_TARGET = 2
GOLD_TARGET = 3

# 카피바라 이미지 파일명
NORMAL_IMAGE = "capybara_normal.png"
BRONZE_IMAGE = "capybara_bronze.png"
GOLD_IMAGE = "capybara_gold.png"
TIME_IMAGE = "capybara_time.png"
BOMB_IMAGE = "trap.png"

# 레벨별 난이도 설정
LEVELS = [
    # LEVEL 1
    {
        "grid": 2,
        "max_count": 1,
        "duration": 2.5,
        "target_score": 50,
        "normal_rate": 100,
        "bronze_rate": 0,
        "gold_rate": 0,
        "time_rate": 0,
        "bomb_rate": 0
    },

    # LEVEL 2
    {
        "grid": 2,
        "max_count": 1,
        "duration": 2.0,
        "target_score": 120,
        "normal_rate": 75,
        "bronze_rate": 25,
        "gold_rate": 0,
        "time_rate": 0,
        "bomb_rate": 0
    },

    # LEVEL 3
    {
        "grid": 3,
        "max_count": 2,
        "duration": 2.0,
        "target_score": 200,
        "normal_rate": 70,
        "bronze_rate": 20,
        "gold_rate": 10,
        "time_rate": 0,
        "bomb_rate": 0
    },

    # LEVEL 4
    {
        "grid": 3,
        "max_count": 2,
        "duration": 1.7,
        "target_score": 290,
        "normal_rate": 55,
        "bronze_rate": 20,
        "gold_rate": 15,
        "time_rate": 5,
        "bomb_rate": 5
    },

    # LEVEL 5
    {
        "grid": 3,
        "max_count": 2,
        "duration": 1.4,
        "target_score": 390,
        "normal_rate": 48,
        "bronze_rate": 25,
        "gold_rate": 15,
        "time_rate": 5,
        "bomb_rate": 7
    },

    # LEVEL 6
    {
        "grid": 4,
        "max_count": 3,
        "duration": 1.6,
        "target_score": 500,
        "normal_rate": 40,
        "bronze_rate": 20,
        "gold_rate": 20,
        "time_rate": 10,
        "bomb_rate": 10
    },

    # LEVEL 7
    {
        "grid": 4,
        "max_count": 2,
        "duration": 1.4,
        "target_score": 620,
        "normal_rate": 30,
        "bronze_rate": 25,
        "gold_rate": 20,
        "time_rate": 10,
        "bomb_rate": 15
    }
]