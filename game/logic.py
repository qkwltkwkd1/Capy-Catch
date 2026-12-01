import random
import time
import math

from game.config import (
    LEVELS,
    LEVEL_TIME,
    TRANSITION_TIME,
    SPAWN_DELAY,
    NORMAL_SCORE
)


class GameLogic:
    def __init__(self):
        # 처음 선택된 배경 테마
        self.theme = 0

        # 게임 상태
        self.state = "menu"

        # 현재 레벨 (0부터 시작)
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

    # 1. 현재 레벨 설정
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

    # 2. 테마 선택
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

    # 3. 게임 및 레벨 시작
    # 새로운 게임 시작
    def start_game(self):
        # 첫 번째 레벨부터 시작
        self.level = 0

        # 전체 점수 초기화
        self.score = 0

        # 첫 번째 레벨 시작
        self.start_level()

    # 현재 레벨 시작
    def start_level(self):
        # 현재 시간 확인
        now = time.monotonic()

        # 게임 진행 상태로 변경
        self.state = "playing"

        # 레벨 시작 시점의 점수 저장
        self.level_start_score = self.score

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

    # 4. 커서 이동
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

    # 5. 카피바라 랜덤 등장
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

        # 카피바라 등장
        for position in selected_positions:
            self.holes[position] = "normal"

        # 카피바라가 등장한 시간 저장
        self.spawn_time = now

    # 등장한 모든 카피바라 제거
    def remove_moles(self, now):
        self.holes.clear()

        # 다음 카피바라 등장 시간 설정
        self.next_spawn_time = now + SPAWN_DELAY

    # 6. 공격 판정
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
            # 해당 카피바라의 종류 확인
            kind = self.holes[self.cursor]

            # 잡은 카피바라만 제거
            del self.holes[self.cursor]

            # 일반 카피바라 점수 처리
            if kind == "normal":
                self.score += NORMAL_SCORE

            print(f"공격 성공! 현재 점수: {self.score}")

            # 모든 카피바라를 잡은 경우
            if len(self.holes) == 0:
                self.next_spawn_time = now + SPAWN_DELAY

            # 목표 점수 달성 여부 확인
            if self.score >= self.get_target_score():
                self.clear_level(now)

    # 7. 제한시간 계산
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

    # 8. 레벨 클리어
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

    # 9. 시간 초과 및 재도전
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

        # 현재 레벨 다시 시작
        self.start_level()

    # 10. 게임 상태 갱신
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

            # 등장 유지시간이 지나면 모두 제거
            if elapsed_time >= duration:
                self.remove_moles(now)

        # 카피바라가 없는 경우
        else:
            # 다음 등장 시간이 되었는지 확인
            if now >= self.next_spawn_time:
                self.spawn_mole(now)