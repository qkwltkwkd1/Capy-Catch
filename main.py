import time

from hardware.lcd import LCD
from hardware.joystick import Joystick

from game.logic import GameLogic
from game.renderer import Renderer


# 새롭게 눌린 버튼 확인
def get_new_pressed(pressed, previous):
    new_pressed = []

    for button in pressed:
        if button not in previous:
            new_pressed.append(button)

    return new_pressed


# 조이스틱 방향 입력 확인
def get_direction(new_pressed):
    if "UP" in new_pressed:
        return "UP"

    elif "DOWN" in new_pressed:
        return "DOWN"

    elif "LEFT" in new_pressed:
        return "LEFT"

    elif "RIGHT" in new_pressed:
        return "RIGHT"

    # 방향 입력이 없는 경우
    return None


# 게임 상태별 입력 처리
def handle_input(logic, new_pressed, now):
    # 방향 입력 확인
    direction = get_direction(new_pressed)

    # 테마 선택 화면
    if logic.state == "menu":

        # 조이스틱 방향 입력
        if direction is not None:
            logic.move_theme(direction)

        # A 버튼으로 게임 시작
        if "A" in new_pressed:
            logic.start_game()

            print("게임 시작!")

    # 게임 진행 화면
    elif logic.state == "playing":

        # B 버튼으로 게임 일시정지
        if "B" in new_pressed:
            logic.pause_game(now)
            return

        # 조이스틱으로 커서 이동
        if direction is not None:
            logic.move_cursor(direction)

        # A 버튼으로 공격
        if "A" in new_pressed:
            logic.hit(now)

    # 일시정지 화면
    elif logic.state == "paused":

        # B 버튼으로 게임 재개
        if "B" in new_pressed:
            logic.resume_game(now)

        # A 버튼으로 테마 선택 화면 복귀
        elif "A" in new_pressed:
            logic.back_to_menu()

    # 재도전 화면
    elif logic.state == "retry":

        # A 버튼으로 현재 레벨 재도전
        if "A" in new_pressed:
            logic.retry_level()

    # 최종 클리어 화면
    elif logic.state == "finished":

        # B 버튼으로 테마 선택 화면 복귀
        if "B" in new_pressed:
            logic.back_to_menu()


# 게임 상태별 화면 출력
def draw_screen(lcd, renderer, logic, now):
    # 테마 선택 화면
    if logic.state == "menu":
        image = renderer.draw_menu(logic.theme)

    # 게임 진행 화면
    elif logic.state == "playing":
        image = renderer.draw_game(logic, now)

    # 일시정지 화면
    elif logic.state == "paused":
        image = renderer.draw_paused(logic)

    # 레벨 클리어 화면
    elif logic.state == "transition":
        image = renderer.draw_level_clear(logic)

    # 재도전 화면
    elif logic.state == "retry":
        image = renderer.draw_retry(logic)

    # 최종 클리어 화면
    elif logic.state == "finished":
        image = renderer.draw_finished(logic)

    # 알 수 없는 상태인 경우
    else:
        return

    # LCD에 이미지 출력
    lcd.show(image)


# 화면 변경 여부 확인
def get_screen_state(logic, now):
    # 게임 진행 중이거나 일시정지 상태인 경우
    if logic.state == "playing" or logic.state == "paused":

        # 남은 제한시간
        remaining_time = logic.remaining(now)

        # 타임스탑 활성화 여부
        time_stopped = logic.is_time_stopped(now)

        # 연기 효과 활성화 여부
        smoke_active = logic.is_smoke_active(now)

    # 게임 진행 중이 아닌 경우
    else:
        remaining_time = 0
        time_stopped = False
        smoke_active = False

    # 화면에 영향을 주는 현재 상태 저장
    screen_state = {
        "state": logic.state,
        "theme": logic.theme,
        "level": logic.level,
        "score": logic.score,
        "cursor": logic.cursor,
        "holes": logic.holes.copy(),
        "remaining_time": remaining_time,
        "bronze_streak": logic.bronze_streak,
        "gold_streak": logic.gold_streak,
        "time_stopped": time_stopped,
        "smoke_active": smoke_active
    }

    return screen_state


# 메인 함수
def main():
    # 게임 로직 초기화
    logic = GameLogic()

    # 렌더러 초기화
    renderer = Renderer()

    # LCD 초기화
    lcd = LCD()

    try:
        # 조이스틱 초기화
        joystick = Joystick()

        try:
            # 이전 버튼 입력 상태
            previous = []

            # 현재 시간
            now = time.monotonic()

            # 시작 화면 출력
            draw_screen(
                lcd,
                renderer,
                logic,
                now
            )

            # 처음 출력한 화면 상태 저장
            previous_screen = get_screen_state(
                logic,
                now
            )

            print("CAPY-CATCH 시작!")

            # 게임 반복 실행
            while True:
                # 현재 눌린 버튼 확인
                pressed = joystick.read()

                # 새롭게 눌린 버튼만 확인
                new_pressed = get_new_pressed(
                    pressed,
                    previous
                )

                # 현재 버튼 상태 저장
                previous = pressed.copy()

                # 현재 시간 확인
                now = time.monotonic()

                # 게임 입력 처리
                handle_input(
                    logic,
                    new_pressed,
                    now
                )

                # 현재 시간 다시 확인
                now = time.monotonic()

                # 게임 상태 갱신
                logic.update(now)

                # 현재 시간 다시 확인
                now = time.monotonic()

                # 현재 화면 상태 확인
                current_screen = get_screen_state(
                    logic,
                    now
                )

                # 이전 화면과 현재 화면이 다른 경우
                if previous_screen != current_screen:

                    # 변경된 화면 출력
                    draw_screen(
                        lcd,
                        renderer,
                        logic,
                        now
                    )

                    # 현재 화면 상태 저장
                    previous_screen = current_screen

                # 50ms 간격으로 입력 확인
                time.sleep(0.05)

        finally:
            # 조이스틱 GPIO 자원 정리
            joystick.cleanup()

    except KeyboardInterrupt:
        print("게임 종료")

    finally:
        # LCD 자원 정리
        lcd.cleanup()


if __name__ == "__main__":
    main()
