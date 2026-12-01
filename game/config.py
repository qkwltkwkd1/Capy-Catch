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

# 일반 카피바라 점수
NORMAL_SCORE = 10

# 일반 카피바라 이미지 파일명
NORMAL_IMAGE = "capybara_normal.png"

# 레벨별 난이도 설정
LEVELS = [
    # LEVEL 1
    {
        "grid": 2,
        "max_count": 1,
        "duration": 2.5,
        "target_score": 50
    },

    # LEVEL 2
    {
        "grid": 2,
        "max_count": 1,
        "duration": 2.0,
        "target_score": 120
    },

    # LEVEL 3
    {
        "grid": 3,
        "max_count": 2,
        "duration": 2.0,
        "target_score": 200
    },

    # LEVEL 4
    {
        "grid": 3,
        "max_count": 2,
        "duration": 1.7,
        "target_score": 290
    },

    # LEVEL 5
    {
        "grid": 3,
        "max_count": 2,
        "duration": 1.4,
        "target_score": 390
    },

    # LEVEL 6
    {
        "grid": 4,
        "max_count": 3,
        "duration": 1.6,
        "target_score": 500
    },

    # LEVEL 7
    {
        "grid": 4,
        "max_count": 2,
        "duration": 1.4,
        "target_score": 620
    }
]