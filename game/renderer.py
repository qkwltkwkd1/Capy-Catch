from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

from game.config import (
    SIZE,
    THEMES,
    NORMAL_IMAGE,
    BRONZE_IMAGE,
    GOLD_IMAGE,
    TIME_IMAGE,
    BOMB_IMAGE,
    BRONZE_TARGET,
    GOLD_TARGET,
    BOMB_SCORE
)

# 프로젝트 최상위 폴더 경로
ROOT = Path(__file__).resolve().parent.parent

# 배경 이미지 폴더 경로
BACKGROUND_DIR = ROOT / "assets" / "backgrounds"

# 캐릭터 이미지 폴더 경로
IMAGE_DIR = ROOT / "assets" / "images"

# 글꼴 파일 경로
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


class Renderer:
    def __init__(self):
        # 배경 이미지 저장
        self.backgrounds = []

        # 테마 미리보기 이미지 저장
        self.previews = []

        # 종류와 게임판 크기별 카피바라 이미지 저장
        self.capybara_images = {}

        # 글꼴 설정
        self.title_font = self.load_font(22)
        self.text_font = self.load_font(12)
        self.theme_font = self.load_font(10)
        self.score_font = self.load_font(14)
        self.result_font = self.load_font(18)

        # 배경 이미지 불러오기
        self.load_backgrounds()

        # 카피바라 이미지 불러오기
        self.load_character()

        # 폭탄 연기 이미지 미리 생성
        self.smoke_image = self.create_smoke_image()

    # 글꼴 불러오기
    def load_font(self, size):
        try:
            return ImageFont.truetype(FONT_PATH, size)

        except OSError:
            print(f"글꼴 파일을 찾을 수 없습니다: {FONT_PATH}")
            return ImageFont.load_default(size=size)

    # 배경 이미지 불러오기
    def load_backgrounds(self):
        for theme in THEMES:
            filename = theme["filename"]
            path = BACKGROUND_DIR / filename

            with Image.open(path) as source:
                image = source.convert("RGB")

            # LCD에 출력할 배경 이미지
            background = image.resize((SIZE, SIZE))
            self.backgrounds.append(background)

            # 메뉴에서 사용할 미리보기 이미지
            preview = image.resize((93, 40))
            self.previews.append(preview)

    # 일반 카피바라를 동색으로 변경
    def create_bronze_image(self, image):
        # 기존 이미지의 투명도 저장
        alpha = image.getchannel("A")

        # 기존 이미지를 흑백 이미지로 변환
        gray_image = image.convert("L")

        # 흑백 이미지에 동색 계열 색상 적용
        bronze_image = ImageOps.colorize(
            gray_image,
            black="#57301c",
            white="#e6a36b"
        )

        # 투명도를 사용할 수 있도록 RGBA로 변환
        bronze_image = bronze_image.convert("RGBA")

        # 기존 이미지의 투명도 복구
        bronze_image.putalpha(alpha)

        return bronze_image

    # 게임판 크기별 이미지 저장
    def save_character_sizes(self, kind, image):
        # 카피바라 종류별 딕셔너리 생성
        self.capybara_images[kind] = {}

        # 2x2 게임판에서 사용할 이미지
        self.capybara_images[kind][2] = ImageOps.contain(
            image,
            (68, 68)
        )

        # 3x3 게임판에서 사용할 이미지
        self.capybara_images[kind][3] = ImageOps.contain(
            image,
            (44, 44)
        )

        # 4x4 게임판에서 사용할 이미지
        self.capybara_images[kind][4] = ImageOps.contain(
            image,
            (40, 40)
        )

    # 카피바라 이미지 불러오기
    def load_character(self):
        # 일반 카피바라 이미지 경로
        normal_path = IMAGE_DIR / NORMAL_IMAGE

        # 일반 카피바라 이미지 불러오기
        with Image.open(normal_path) as source:
            normal_image = source.convert("RGBA")

        # 일반 카피바라 이미지 저장
        self.save_character_sizes(
            "normal",
            normal_image
        )

        # 동색 카피바라 이미지 경로
        bronze_path = IMAGE_DIR / BRONZE_IMAGE

        # 동색 이미지 파일이 존재하는 경우
        if bronze_path.exists():
            with Image.open(bronze_path) as source:
                bronze_image = source.convert("RGBA")

        # 동색 이미지 파일이 없는 경우
        else:
            bronze_image = self.create_bronze_image(
                normal_image
            )

        # 동색 카피바라 이미지 저장
        self.save_character_sizes(
            "bronze",
            bronze_image
        )

        # 골드 카피바라 이미지 경로
        gold_path = IMAGE_DIR / GOLD_IMAGE

        # 골드 카피바라 이미지 불러오기
        with Image.open(gold_path) as source:
            gold_image = source.convert("RGBA")

        # 골드 카피바라 이미지 저장
        self.save_character_sizes(
            "gold",
            gold_image
        )

        # 산신령 카피바라 이미지 경로
        time_path = IMAGE_DIR / TIME_IMAGE

        # 산신령 카피바라 이미지 불러오기
        with Image.open(time_path) as source:
            time_image = source.convert("RGBA")

        # 산신령 카피바라 이미지 저장
        self.save_character_sizes(
            "time",
            time_image
        )

        # 폭탄 이미지 경로
        bomb_path = IMAGE_DIR / BOMB_IMAGE

        # 폭탄 이미지 불러오기
        with Image.open(bomb_path) as source:
            bomb_image = source.convert("RGBA")

        # 폭탄 이미지 저장
        self.save_character_sizes(
            "bomb",
            bomb_image
        )

    # 텍스트 가운데 정렬
    def draw_text(self, draw, text, x, y, font, color):
        draw.text(
            (x, y),
            text,
            font=font,
            fill=color,
            anchor="mm"
        )

    # 시작 및 테마 선택 화면
    def draw_menu(self, selected_theme):
        # 현재 선택된 테마를 배경으로 사용
        image = self.backgrounds[selected_theme].copy()

        # 이미지 위에 그림을 그릴 객체 생성
        draw = ImageDraw.Draw(image)

        # 시작 화면 패널
        draw.rounded_rectangle(
            (8, 8, 232, 232),
            radius=14,
            fill="#fff7e7"
        )

        # 게임 제목
        self.draw_text(
            draw,
            "CAPY-CATCH!",
            120, 25,
            self.title_font,
            "#644936"
        )

        # 테마 선택 안내 문구
        self.draw_text(
            draw,
            "CHOOSE YOUR THEME",
            120, 46,
            self.text_font,
            "#96765d"
        )

        # 테마 4개를 2x2 형태로 배치
        for i in range(len(THEMES)):
            row = i // 2
            col = i % 2

            x = 19 + col * 105
            y = 63 + row * 67

            # 선택한 테마
            if i == selected_theme:
                border_color = "#c5823e"
                border_width = 3
                card_color = "#ffe3a4"

            # 선택하지 않은 테마
            else:
                border_color = "#e8ddc9"
                border_width = 1
                card_color = "#e8ddc9"

            # 테마 선택 카드
            draw.rounded_rectangle(
                (x - 3, y - 3, x + 96, y + 60),
                radius=7,
                fill=card_color,
                outline=border_color,
                width=border_width
            )

            # 테마 미리보기 이미지 표시
            image.paste(
                self.previews[i],
                (x, y)
            )

            # 테마 이름 표시
            self.draw_text(
                draw,
                THEMES[i]["name"],
                x + 46, y + 50,
                self.theme_font,
                "#694b36"
            )

        # 조작 안내
        self.draw_text(
            draw,
            "JOYSTICK: CHOOSE  A: START",
            120, 214,
            self.text_font,
            "#694b36"
        )

        return image

    # 선택한 배경 이미지 반환
    def draw_background(self, selected_theme):
        return self.backgrounds[selected_theme].copy()

    # 상단 게임 정보 표시
    def draw_status(self, draw, logic, now):
        # 상단 정보 표시 영역
        draw.rounded_rectangle(
            (8, 5, SIZE - 8, 45),
            radius=8,
            fill="#fff7e7"
        )

        # 현재 레벨 표시
        self.draw_text(
            draw,
            f"LEVEL {logic.level + 1}",
            50, 15,
            self.text_font,
            "#644936"
        )

        # 남은 시간 계산
        remaining_time = logic.remaining(now)

        # 타임스탑 효과가 적용된 경우
        if logic.is_time_stopped(now):
            time_color = "#467fae"
            time_text = f"STOP: {remaining_time}s"

        # 남은 시간이 5초 이하인 경우
        elif remaining_time <= 5:
            time_color = "#d9534f"
            time_text = f"TIME: {remaining_time}s"

        # 일반적인 상태
        else:
            time_color = "#644936"
            time_text = f"TIME: {remaining_time}s"

        # 남은 시간 표시
        self.draw_text(
            draw,
            time_text,
            182, 15,
            self.text_font,
            time_color
        )

        # 현재 목표 점수
        target_score = logic.get_target_score()

        # 현재 점수 및 목표 점수 표시
        self.draw_text(
            draw,
            f"SCORE: {logic.score} / {target_score}",
            SIZE // 2, 33,
            self.score_font,
            "#644936"
        )

    # 동색 및 골드 연속 성공 횟수 표시
    def draw_streak(self, draw, logic):
        # 연속 성공 횟수 표시 영역
        draw.rounded_rectangle(
            (8, 48, SIZE - 8, 63),
            radius=5,
            fill="#fff7e7"
        )

        # 동색 카피바라 연속 성공 횟수
        self.draw_text(
            draw,
            f"BRONZE: {logic.bronze_streak}/{BRONZE_TARGET}",
            65, 55,
            self.theme_font,
            "#ad673a"
        )

        # 골드 카피바라 연속 성공 횟수
        self.draw_text(
            draw,
            f"GOLD: {logic.gold_streak}/{GOLD_TARGET}",
            175, 55,
            self.theme_font,
            "#96701c"
        )

    # 폭탄 연기 이미지 생성
    def create_smoke_image(self):
        # 투명한 이미지 생성
        smoke = Image.new(
            "RGBA",
            (150, 130),
            (0, 0, 0, 0)
        )

        # 연기를 그릴 객체 생성
        draw = ImageDraw.Draw(smoke)

        # 연기의 바깥쪽 색상
        dark_color = (95, 95, 100, 255)

        # 연기의 안쪽 색상
        light_color = (145, 145, 150, 255)

        # 여러 개의 원을 겹쳐 연기 모양 생성
        draw.ellipse(
            (8, 35, 73, 100),
            fill=dark_color
        )

        draw.ellipse(
            (40, 5, 110, 75),
            fill=dark_color
        )

        draw.ellipse(
            (80, 30, 145, 95),
            fill=dark_color
        )

        draw.ellipse(
            (40, 55, 115, 125),
            fill=dark_color
        )

        draw.ellipse(
            (5, 65, 65, 120),
            fill=dark_color
        )

        # 연기 내부에 밝은 원 추가
        draw.ellipse(
            (35, 30, 85, 80),
            fill=light_color
        )

        draw.ellipse(
            (75, 45, 125, 95),
            fill=light_color
        )

        draw.ellipse(
            (25, 65, 75, 115),
            fill=light_color
        )

        # 연기 중앙에 감점 표시
        self.draw_text(
            draw,
            str(BOMB_SCORE),
            75, 65,
            self.title_font,
            "#fff0a5"
        )

        return smoke

    # 폭탄 연기 효과 출력
    def draw_smoke(self, image):
        # 연기 이미지의 크기
        smoke_width = self.smoke_image.width
        smoke_height = self.smoke_image.height

        # 게임판 가로 중앙에 배치
        smoke_x = (SIZE - smoke_width) // 2

        # 게임판 세로 중앙에 배치
        smoke_y = 67 + (148 - smoke_height) // 2

        # 투명도를 유지하여 연기 이미지 합성
        image.paste(
            self.smoke_image,
            (smoke_x, smoke_y),
            self.smoke_image
        )

    # 게임 화면 그리기
    def draw_game(self, logic, now):
        # 선택된 배경 이미지 가져오기
        image = self.backgrounds[logic.theme].copy()

        # 그림을 그릴 객체 생성
        draw = ImageDraw.Draw(image)

        # 상단 게임 정보 표시
        self.draw_status(draw, logic, now)

        # 연속 성공 횟수 표시
        self.draw_streak(draw, logic)

        # 현재 레벨의 게임판 크기
        grid_size = logic.get_grid_size()

        # 게임판 시작 위치
        board_x = 10
        board_y = 67

        # 게임판 전체 크기
        board_width = SIZE - 20
        board_height = 148

        # 구멍 하나가 차지하는 공간
        cell_width = board_width // grid_size
        cell_height = board_height // grid_size

        # 전체 구멍 개수
        total_holes = grid_size * grid_size

        # 2x2 게임판 설정
        if grid_size == 2:
            hole_rx = 34
            hole_ry = 12
            hole_offset = 16
            character_offset = 17
            cursor_radius = 8
            cursor_width = 3

        # 3x3 게임판 설정
        elif grid_size == 3:
            hole_rx = 23
            hole_ry = 8
            hole_offset = 10
            character_offset = 10
            cursor_radius = 6
            cursor_width = 3

        # 4x4 게임판 설정
        else:
            hole_rx = 17
            hole_ry = 5
            hole_offset = 7
            character_offset = 8
            cursor_radius = 4
            cursor_width = 2

        # 모든 구멍 그리기
        for i in range(total_holes):

            # 현재 구멍의 행과 열
            row = i // grid_size
            col = i % grid_size

            # 각 칸의 시작 위치
            x = board_x + col * cell_width
            y = board_y + row * cell_height

            # 각 칸의 중앙 좌표
            center_x = x + cell_width // 2
            center_y = y + cell_height // 2

            # 구멍의 중심을 조금 아래로 배치
            hole_y = center_y + hole_offset

            # 구멍 바깥쪽 테두리
            draw.ellipse(
                (
                    center_x - hole_rx - 3,
                    hole_y - hole_ry - 2,
                    center_x + hole_rx + 3,
                    hole_y + hole_ry + 2
                ),
                fill="#d5bd92"
            )

            # 구멍 내부
            draw.ellipse(
                (
                    center_x - hole_rx,
                    hole_y - hole_ry,
                    center_x + hole_rx,
                    hole_y + hole_ry
                ),
                fill="#634735",
                outline="#9d7653",
                width=2
            )

            # 현재 구멍에 카피바라가 있는 경우
            if i in logic.holes:

                # 현재 카피바라 종류 확인
                kind = logic.holes[i]

                # 종류와 게임판 크기에 맞는 이미지
                character = self.capybara_images[kind][grid_size]

                # 카피바라 이미지 크기
                char_width = character.width
                char_height = character.height

                # 카피바라 이미지 X 좌표
                char_x = center_x - char_width // 2

                # 카피바라 이미지 Y 좌표
                char_y = (
                    hole_y - char_height + character_offset
                )

                # 카피바라 이미지가 칸 위로 벗어나지 않도록 처리
                if char_y < y + 2:
                    char_y = y + 2

                # 카피바라 이미지가 칸 아래로 벗어나지 않도록 처리
                if char_y + char_height > y + cell_height - 2:
                    char_y = y + cell_height - char_height - 2

                # 투명도를 유지하여 이미지 합성
                image.paste(
                    character,
                    (char_x, char_y),
                    character
                )

            # 현재 선택된 커서 표시
            if i == logic.cursor:
                padding = 0

                draw.rounded_rectangle(
                    (
                        x + padding,
                        y + padding,
                        x + cell_width - padding,
                        y + cell_height - padding
                    ),
                    radius=cursor_radius,
                    outline="#fff18a",
                    width=cursor_width
                )

        # 하단 조작 안내
        draw.rounded_rectangle(
            (8, 218, SIZE - 8, 234),
            radius=5,
            fill="#fff7e7"
        )

        self.draw_text(
            draw,
            "A: CATCH  B: PAUSE",
            SIZE // 2, 226,
            self.theme_font,
            "#644936"
        )

        # 폭탄 연기 효과가 활성화된 경우
        if logic.is_smoke_active(now):
            self.draw_smoke(image)

        return image

    # 일시정지 화면 출력
    def draw_paused(self, logic):
        # 일시정지 시작 시점의 게임 화면 가져오기
        image = self.draw_game(logic, logic.pause_started)

        # 기존 게임 화면을 어둡게 만들기
        overlay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 120))
        image.paste(overlay, (0, 0), overlay)

        draw = ImageDraw.Draw(image)

        # 일시정지 화면 배경
        draw.rounded_rectangle(
            (20, 44, 220, 196),
            radius=12,
            fill="#fff7e7",
            outline="#d4b990",
            width=2
        )

        # 일시정지 아이콘
        draw.rounded_rectangle(
            (109, 56, 117, 78),
            radius=2,
            fill="#96765d"
        )
        draw.rounded_rectangle(
            (123, 56, 131, 78),
            radius=2,
            fill="#96765d"
        )

        # 일시정지 제목
        self.draw_text(
            draw,
            "PAUSED",
            SIZE // 2, 96,
            self.title_font,
            "#644936"
        )

        # 안내 문구
        self.draw_text(
            draw,
            "TAKE A LITTLE BREAK!",
            SIZE // 2, 117,
            self.theme_font,
            "#96765d"
        )

        # 게임 재개 버튼
        draw.rounded_rectangle(
            (36, 132, 204, 155),
            radius=6,
            fill="#cbdba8"
        )
        self.draw_text(
            draw,
            "B: RESUME",
            SIZE // 2, 143,
            self.text_font,
            "#52633a"
        )

        # 메뉴 복귀 버튼
        draw.rounded_rectangle(
            (36, 162, 204, 185),
            radius=6,
            fill="#ebd8bf"
        )
        self.draw_text(
            draw,
            "A: BACK TO MENU",
            SIZE // 2, 173,
            self.text_font,
            "#644936"
        )

        return image

    # 레벨 클리어 화면
    def draw_level_clear(self, logic):
        # 선택된 배경 이미지 가져오기
        image = self.backgrounds[logic.theme].copy()

        draw = ImageDraw.Draw(image)

        # 결과 화면 패널
        draw.rounded_rectangle(
            (12, 45, 228, 195),
            radius=15,
            fill="#fff7e7",
            outline="#d5bd92",
            width=2
        )

        # 레벨 클리어 문구
        self.draw_text(
            draw,
            f"LEVEL {logic.level + 1} CLEAR!",
            120, 80,
            self.result_font,
            "#644936"
        )

        # 현재 점수
        self.draw_text(
            draw,
            f"SCORE: {logic.score}",
            120, 115,
            self.score_font,
            "#644936"
        )

        # 다음 레벨 안내
        self.draw_text(
            draw,
            f"NEXT: LEVEL {logic.level + 2}",
            120, 145,
            self.text_font,
            "#96765d"
        )

        # 레벨 전환 안내
        self.draw_text(
            draw,
            "GET READY!",
            120, 170,
            self.text_font,
            "#96765d"
        )

        return image

    # 시간 초과 및 재도전 화면
    def draw_retry(self, logic):
        # 선택된 배경 이미지 가져오기
        image = self.backgrounds[logic.theme].copy()

        draw = ImageDraw.Draw(image)

        # 재도전 화면 패널
        draw.rounded_rectangle(
            (12, 40, 228, 200),
            radius=15,
            fill="#fff7e7",
            outline="#d5bd92",
            width=2
        )

        # 시간 초과 문구
        self.draw_text(
            draw,
            "TIME'S UP!",
            120, 67,
            self.title_font,
            "#c46b58"
        )

        # 현재 레벨
        self.draw_text(
            draw,
            f"LEVEL {logic.level + 1}",
            120, 94,
            self.text_font,
            "#644936"
        )

        # 현재 목표 점수
        target_score = logic.get_target_score()

        # 획득 점수 및 목표 점수
        self.draw_text(
            draw,
            f"SCORE: {logic.score} / {target_score}",
            120, 118,
            self.score_font,
            "#644936"
        )

        # 재도전 시 시작할 점수
        self.draw_text(
            draw,
            f"RETRY SCORE: {logic.level_start_score}",
            120, 144,
            self.theme_font,
            "#96765d"
        )

        # 재도전 버튼
        draw.rounded_rectangle(
            (55, 161, 185, 185),
            radius=7,
            fill="#ffe3a4"
        )

        self.draw_text(
            draw,
            "A: RETRY",
            120, 173,
            self.text_font,
            "#644936"
        )

        return image

    # 최종 게임 클리어 화면
    def draw_finished(self, logic):
        # 선택된 배경 이미지 가져오기
        image = self.backgrounds[logic.theme].copy()

        draw = ImageDraw.Draw(image)

        # 최종 결과 화면 패널
        draw.rounded_rectangle(
            (12, 40, 228, 200),
            radius=15,
            fill="#fff7e7",
            outline="#d5bd92",
            width=2
        )

        # 최종 클리어 문구
        self.draw_text(
            draw,
            "ALL CLEAR!",
            120, 68,
            self.title_font,
            "#c5823e"
        )

        # 축하 문구
        self.draw_text(
            draw,
            "CONGRATULATIONS!",
            120, 97,
            self.text_font,
            "#96765d"
        )

        # 최종 점수
        self.draw_text(
            draw,
            f"FINAL SCORE: {logic.score}",
            120, 130,
            self.score_font,
            "#644936"
        )

        # 메뉴 복귀 버튼
        draw.rounded_rectangle(
            (35, 161, 205, 185),
            radius=7,
            fill="#ffe3a4"
        )

        self.draw_text(
            draw,
            "B: BACK TO MENU",
            120, 173,
            self.text_font,
            "#644936"
        )

        return image