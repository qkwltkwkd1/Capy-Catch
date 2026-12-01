import random
import time
import math

from game.config import (
    LEVELS,
    LEVEL_TIME,
    TRANSITION_TIME,
    SPAWN_DELAY,
    NORMAL_SCORE,
    BRONZE_SCORE,
    GOLD_SCORE,
    BRONZE_TARGET,
    GOLD_TARGET
)


class GameLogic:
    def __init__(self):
        # 처음 선택된 배경 테마
        self.theme = 0

        # 게임 상태
        self.state = "menu"

        # 현재 레벨
        self.level = 0

        # 현재 점수
        self.score = 0

        # 현재 레벨 시작 시점의 점수
        self.level_start_score = 0

        # 현재 커서 위치
        self.cursor = 0

        # 등장한 카피바라 저장
        # 구멍 번호: 카피바라 종류
        self.holes = {}

        # 카피바라 등장 시간
        self.spawn_time = 0.0

        # 다음 카피바라 등장 예정 시간
        self.next_spawn_time = 0.0

        # 현재 레벨 시작 시간
        self.level_started = 0.0

        # 레벨 클리어 시간
        self.clear_time = 0.0

        # 동색 카피바라 연속 성공 횟수
        self.bronze_streak = 0

        # 골드 카피바라 연속 성공 횟수
        self.gold_streak = 0

        # 재도전 시 복구할 연속 성공 횟수
        self.level_start_bronze = 0
        self.level_start_gold = 0

    # 현재 레벨 설정 가져오기
    def get_level_config(self):
        return LEVELS[self.level]

    # 현재 게임판 크기 가져오기
    def get_grid_size(self):
        config = self.get_level_config()
        return config["grid"]

    # 현재 레벨 목표 점수 가져오기
    def get_target_score(self):
        config = self.get_level_config()
        return config["target_score"]

    # 테마 선택
    def move_theme(self, direction):
        # 위쪽 이동
        if direction == "UP":
            if self.theme >= 2:
                self.theme -= 2

        # 아래쪽 이동
        elif direction == "DOWN":
            if self.theme < 2:
                self.theme += 2

        # 왼쪽 이동
        elif direction == "LEFT":
            if self.theme % 2 == 1:
                self.theme -= 1

        # 오른쪽 이동
        elif direction == "RIGHT":
            if self.theme % 2 == 0:
                self.theme += 1

    # 새로운 게임 시작
    def start_game(self):
        # 첫 번째 레벨부터 시작
        self.level = 0

        # 전체 점수 초기화
        self.score = 0

        # 연속 성공 횟수 초기화
        self.bronze_streak = 0
        self.gold_streak = 0

        # 첫 번째 레벨 시작
        self.start_level()

    # 현재 레벨 시작
    def start_level(self):
        now = time.monotonic()

        # 게임 진행 상태로 변경
        self.state = "playing"

        # 레벨 시작 시점의 점수 저장
        self.level_start_score = self.score

        # 레벨 시작 시점의 연속 성공 횟수 저장
        self.level_start_bronze = self.bronze_streak
        self.level_start_gold = self.gold_streak

        # 커서 위치 초기화
        self.cursor = 0

        # 기존 카피바라 제거
        self.holes.clear()

        # 카피바라 등장 시간 초기화
        self.spawn_time = 0.0

        # 레벨 시작 시간 저장
        self.level_started = now

        # 다음 카피바라 등장 예정 시간
        self.next_spawn_time = now + SPAWN_DELAY

        print(f"LEVEL {self.level + 1} 시작!")
        print(f"현재 점수: {self.score}")
        print(f"목표 점수: {self.get_target_score()}")

    # 커서 이동
    def move_cursor(self, direction):
        # 현재 레벨의 게임판 크기
        grid_size = self.get_grid_size()

        # 현재 커서의 행과 열 계산
        row = self.cursor // grid_size
        col = self.cursor % grid_size

        # 위쪽 이동
        if direction == "UP":
            if row > 0:
                row -= 1

        # 아래쪽 이동
        elif direction == "DOWN":
            if row < grid_size - 1:
                row += 1

        # 왼쪽 이동
        elif direction == "LEFT":
            if col > 0:
                col -= 1

        # 오른쪽 이동
        elif direction == "RIGHT":
            if col < grid_size - 1:
                col += 1

        # 행과 열을 다시 커서 번호로 변환
        self.cursor = row * grid_size + col

    # 등장할 카피바라 종류 결정
    def random_kind(self):
        # 현재 레벨 설정 가져오기
        config = self.get_level_config()

        # 종류별 등장 확률
        normal_rate = config["normal_rate"]
        bronze_rate = config["bronze_rate"]
        gold_rate = config["gold_rate"]

        # 전체 확률 합계
        total_rate = normal_rate + bronze_rate + gold_rate

        # 전체 확률 범위에서 무작위 숫자 생성
        number = random.randint(1, total_rate)

        # 일반 카피바라 등장
        if number <= normal_rate:
            return "normal"

        # 동색 카피바라 등장
        elif number <= normal_rate + bronze_rate:
            return "bronze"

        # 골드 카피바라 등장
        else:
            return "gold"

    # 카피바라 랜덤 등장
    def spawn_mole(self, now):
        # 현재 레벨 설정 가져오기
        config = self.get_level_config()

        # 현재 게임판 크기
        grid_size = config["grid"]

        # 최대 등장 개수
        max_count = config["max_count"]

        # 전체 구멍 개수
        total_holes = grid_size * grid_size

        # 실제 등장할 카피바라 개수
        count = random.randint(1, max_count)

        # 등장 가능한 구멍 번호 목록
        positions = []

        for i in range(total_holes):
            positions.append(i)

        # 중복되지 않는 구멍을 무작위로 선택
        selected_positions = random.sample(
            positions,
            count
        )

        # 각 구멍에 카피바라 등장
        for position in selected_positions:
            # 등장할 카피바라 종류 결정
            kind = self.random_kind()

            # 구멍 번호와 카피바라 종류 저장
            self.holes[position] = kind

        # 카피바라 등장 시간 저장
        self.spawn_time = now

    # 등장 유지시간이 지난 카피바라 제거
    def remove_moles(self, now):
        # 잡지 못한 카피바라 종류 확인
        for kind in self.holes.values():

            # 동색 카피바라를 놓친 경우
            if kind == "bronze":
                self.bronze_streak = 0

                print("동색 카피바라 연속 성공 초기화")

            # 골드 카피바라를 놓친 경우
            elif kind == "gold":
                self.gold_streak = 0

                print("골드 카피바라 연속 성공 초기화")

        # 남아 있는 카피바라 모두 제거
        self.holes.clear()

        # 다음 카피바라 등장 시간 설정
        self.next_spawn_time = now + SPAWN_DELAY

    # 동색 카피바라 공격 성공 처리
    def catch_bronze(self):
        # 동색 연속 성공 횟수 증가
        self.bronze_streak += 1

        print(
            f"BRONZE: {self.bronze_streak}/{BRONZE_TARGET}"
        )

        # 연속 2회 성공한 경우
        if self.bronze_streak >= BRONZE_TARGET:

            # 보너스 점수 지급
            self.score += BRONZE_SCORE

            # 연속 성공 횟수 초기화
            self.bronze_streak = 0

            print(f"BRONZE BONUS! +{BRONZE_SCORE}")

    # 골드 카피바라 공격 성공 처리
    def catch_gold(self):
        # 골드 연속 성공 횟수 증가
        self.gold_streak += 1

        print(
            f"GOLD: {self.gold_streak}/{GOLD_TARGET}"
        )

        # 연속 3회 성공한 경우
        if self.gold_streak >= GOLD_TARGET:

            # 보너스 점수 지급
            self.score += GOLD_SCORE

            # 연속 성공 횟수 초기화
            self.gold_streak = 0

            print(f"GOLD BONUS! +{GOLD_SCORE}")

    # 공격 판정
    def hit(self, now):
        # 게임 중이 아니면 공격하지 않음
        if self.state != "playing":
            return

        # 레벨 제한시간 확인
        if now - self.level_started >= LEVEL_TIME:
            self.fail_level()
            return

        # 현재 레벨 설정 가져오기
        config = self.get_level_config()

        # 카피바라 등장 유지시간
        duration = config["duration"]

        # 등장한 카피바라가 없는 경우
        if len(self.holes) == 0:
            return

        # 이미 등장 유지시간이 지난 경우
        if now - self.spawn_time >= duration:
            self.remove_moles(now)
            return

        # 현재 커서 위치에 카피바라가 있는 경우
        if self.cursor in self.holes:

            # 해당 카피바라 종류 확인
            kind = self.holes[self.cursor]

            # 잡은 카피바라만 제거
            del self.holes[self.cursor]

            # 일반 카피바라 공격
            if kind == "normal":
                self.score += NORMAL_SCORE

                print(f"NORMAL +{NORMAL_SCORE}")

            # 동색 카피바라 공격
            elif kind == "bronze":
                self.catch_bronze()

            # 골드 카피바라 공격
            elif kind == "gold":
                self.catch_gold()

            print(f"현재 점수: {self.score}")

            # 모든 카피바라를 잡은 경우
            if len(self.holes) == 0:
                self.next_spawn_time = now + SPAWN_DELAY

            # 목표 점수 달성 여부 확인
            if self.score >= self.get_target_score():
                self.clear_level(now)

    # 남은 시간 계산
    def remaining(self, now):
        # 레벨 시작 후 지난 시간
        elapsed_time = now - self.level_started

        # 남은 시간 계산
        remaining_time = LEVEL_TIME - elapsed_time

        # 남은 시간이 음수가 되지 않도록 처리
        if remaining_time < 0:
            remaining_time = 0

        # 올림 처리하여 정수로 반환
        return math.ceil(remaining_time)

    # 레벨 클리어
    def clear_level(self, now):
        # 등장한 카피바라 제거
        self.holes.clear()

        # 레벨 클리어 시간 저장
        self.clear_time = now

        # 마지막 레벨인지 확인
        if self.level == len(LEVELS) - 1:
            self.state = "finished"

            print("ALL CLEAR!")
            print(f"최종 점수: {self.score}")

        # 마지막 레벨이 아닌 경우
        else:
            self.state = "transition"

            print(f"LEVEL {self.level + 1} CLEAR!")

    # 다음 레벨 시작
    def next_level(self):
        if self.level < len(LEVELS) - 1:

            # 다음 레벨로 변경
            self.level += 1

            # 변경된 레벨 시작
            self.start_level()

    # 제한시간 내 목표 점수 달성 실패
    def fail_level(self):
        # 재도전 상태로 변경
        self.state = "retry"

        # 등장한 카피바라 제거
        self.holes.clear()

        print("제한시간 초과!")
        print(f"현재 점수: {self.score}")

    # 현재 레벨 재도전
    def retry_level(self):
        # 레벨 시작 시점의 점수로 복구
        self.score = self.level_start_score

        # 레벨 시작 시점의 연속 성공 횟수로 복구
        self.bronze_streak = self.level_start_bronze
        self.gold_streak = self.level_start_gold

        # 현재 레벨 다시 시작
        self.start_level()

    # 게임 상태 갱신
    def update(self, now):
        # 레벨 클리어 화면인 경우
        if self.state == "transition":
            elapsed_time = now - self.clear_time

            # 2초 후 다음 레벨 시작
            if elapsed_time >= TRANSITION_TIME:
                self.next_level()

            return

        # 게임 중이 아니면 실행하지 않음
        if self.state != "playing":
            return

        # 제한시간 확인
        if now - self.level_started >= LEVEL_TIME:
            self.fail_level()
            return

        # 현재 레벨 설정 가져오기
        config = self.get_level_config()

        # 카피바라 등장 유지시간
        duration = config["duration"]

        # 카피바라가 등장해 있는 경우
        if len(self.holes) > 0:
            elapsed_time = now - self.spawn_time

            # 등장 유지시간이 지나면 제거
            if elapsed_time >= duration:
                self.remove_moles(now)

        # 카피바라가 없는 경우
        else:
            # 다음 등장 시간이 되었는지 확인
            if now >= self.next_spawn_time:
                self.spawn_mole(now)