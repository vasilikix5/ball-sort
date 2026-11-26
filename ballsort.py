import pygame
import random
import math


SCREEN_WIDTH, SCREEN_HEIGHT = 480, 640
TUBE_WIDTH, TUBE_HEIGHT = 60, 240
BALL_RADIUS = 25
TUBE_CAPACITY = 4
NUM_COLORS = 4
NUM_TUBES = NUM_COLORS + 1
FPS = 60
MAX_MOVES = 30
MAX_TIME = 30 * 1000


BACKGROUND_COLOR_LIGHT = (240, 240, 240)
BACKGROUND_COLOR_DARK = (30, 30, 30)
TUBE_COLOR_LIGHT = (70, 70, 70)
TUBE_COLOR_DARK = (200, 200, 200)

BALL_COLORS = [
    (255, 99, 71),
    (135, 206, 250),
    (255, 215, 0),
    (124, 252, 0),
    (221, 160, 221),
    (255, 165, 0),
    (64, 224, 208),
    (199, 21, 133)
]

CONFETTI_COLORS = BALL_COLORS[:5]


pygame.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Ball Sort Puzzle")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)
large_font = pygame.font.SysFont("Arial", 48)




BUTTON_TOP_MARGIN = 60

RESET_BUTTON_WIDTH, RESET_BUTTON_HEIGHT = 150, 50

left_x = SCREEN_WIDTH // 2 - RESET_BUTTON_WIDTH - 10
right_x = SCREEN_WIDTH // 2 + 10

reset_button_rect = pygame.Rect(
    left_x,
    BUTTON_TOP_MARGIN,
    RESET_BUTTON_WIDTH,
    RESET_BUTTON_HEIGHT
)

undo_button_rect = pygame.Rect(
    left_x,
    BUTTON_TOP_MARGIN + 70,
    RESET_BUTTON_WIDTH,
    RESET_BUTTON_HEIGHT
)

hint_button_rect = pygame.Rect(
    left_x,
    BUTTON_TOP_MARGIN + 140,
    RESET_BUTTON_WIDTH,
    RESET_BUTTON_HEIGHT
)

pause_button_rect = pygame.Rect(
    right_x,
    BUTTON_TOP_MARGIN,
    RESET_BUTTON_WIDTH,
    RESET_BUTTON_HEIGHT
)

add_tube_button_rect = pygame.Rect(
    right_x,
    BUTTON_TOP_MARGIN + 70,
    RESET_BUTTON_WIDTH,
    RESET_BUTTON_HEIGHT
)

toggle_theme_button_rect = pygame.Rect(
    right_x,
    BUTTON_TOP_MARGIN + 140,
    RESET_BUTTON_WIDTH,
    RESET_BUTTON_HEIGHT
)


back_button_rect = pygame.Rect(
    SCREEN_WIDTH // 2 - 25,
    SCREEN_HEIGHT - 30,
    50,
    25
)



win_alpha = 0
confetti_particles = []

hint_pair = None

dark_mode = True

saved_game_state = None

history = []



class ConfettiParticle:

    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(-50, -10)

        self.size = random.randint(5, 10)

        self.color = random.choice(CONFETTI_COLORS)

        self.speed = random.uniform(1, 3)

        self.angle = random.uniform(0, 2 * math.pi)

        self.spin = random.uniform(-0.1, 0.1)

    def update(self):

        self.y += self.speed

        self.angle += self.spin

        if self.y > SCREEN_HEIGHT:
            self.y = random.randint(-50, -10)
            self.x = random.randint(0, SCREEN_WIDTH)

    def draw(self, surface):

        points = []

        for i in range(4):

            angle = self.angle + i * math.pi / 2

            dx = math.cos(angle) * self.size
            dy = math.sin(angle) * self.size

            points.append(
                (
                    self.x + dx,
                    self.y + dy
                )
            )

        pygame.draw.polygon(
            surface,
            self.color,
            points
        )




class Tube:

    def __init__(self, x, y):

        self.rect = pygame.Rect(
            x,
            y,
            TUBE_WIDTH,
            TUBE_HEIGHT
        )

        self.balls = []

        self.completed_color = None

    def draw(self, surface, is_selected=False):

        pulse = 3 + int(
            2 * math.sin(
                pygame.time.get_ticks() / 200
            )
        )

        if self.is_completed():

            pygame.draw.rect(
                surface,
                self.completed_color,
                self.rect,
                pulse
            )

        else:

            color = (
                TUBE_COLOR_DARK
                if dark_mode
                else TUBE_COLOR_LIGHT
            )

            pygame.draw.rect(
                surface,
                color,
                self.rect,
                3
            )

        for i, color_index in enumerate(self.balls):

            color = BALL_COLORS[color_index]

            cx = self.rect.centerx

            cy = (
                self.rect.bottom
                - BALL_RADIUS
                - i * (BALL_RADIUS * 2 + 5)
            )

            if (
                is_selected
                and i == len(self.balls) - 1
            ):

                bounce_height = abs(
                    math.sin(
                        pygame.time.get_ticks() / 200
                    ) * 8
                )

                cy -= bounce_height

            pygame.draw.circle(
                surface,
                color,
                (int(cx), int(cy)),
                BALL_RADIUS
            )

    def add_ball(self, color):

        if len(self.balls) < TUBE_CAPACITY:

            self.balls.append(color)

    def remove_ball(self):

        if self.balls:

            return self.balls.pop()

        return None

    def top_color(self):

        if self.balls:

            return self.balls[-1]

        return None

    def is_full(self):

        return len(self.balls) == TUBE_CAPACITY

    def is_empty(self):

        return not self.balls

    def can_receive(self, color):

        return (
            not self.is_full()
            and (
                self.is_empty()
                or self.top_color() == color
            )
        )

    def is_completed(self):

        if (
            len(self.balls) == TUBE_CAPACITY
            and len(set(self.balls)) == 1
        ):

            self.completed_color = BALL_COLORS[
                self.balls[0]
            ]

            return True

        return False


def clone_tubes(tubes):

    new_tubes = []

    for t in tubes:

        new_tube = Tube(
            t.rect.x,
            t.rect.y
        )

        new_tube.balls = t.balls.copy()

        new_tube.completed_color = (
            t.completed_color
        )

        new_tubes.append(new_tube)

    return new_tubes




def create_game(num_tubes=NUM_TUBES):

    tubes = []

    margin = 20

    spacing = (
        SCREEN_WIDTH
        - num_tubes * TUBE_WIDTH
        - 2 * margin
    ) // max(num_tubes - 1, 1)

    for i in range(num_tubes):

        x = (
            margin
            + i * (TUBE_WIDTH + spacing)
        )

        y = (
            SCREEN_HEIGHT
            - TUBE_HEIGHT
            - 40
        )

        tubes.append(
            Tube(x, y)
        )

    balls = [
        i
        for i in range(NUM_COLORS)
        for _ in range(TUBE_CAPACITY)
    ]

    random.shuffle(balls)

    fill_tubes = tubes[:-1]

    ball_index = 0

    while ball_index < len(balls):

        for tube in fill_tubes:

            if (
                len(tube.balls)
                < TUBE_CAPACITY
                and ball_index < len(balls)
            ):

                tube.add_ball(
                    balls[ball_index]
                )

                ball_index += 1

    return tubes




def draw_buttons(paused):

    pygame.draw.rect(
        screen,
        (0, 128, 0),
        reset_button_rect
    )

    screen.blit(
        font.render(
            "Reset",
            True,
            (255, 255, 255)
        ),
        reset_button_rect.move(30, 10)
    )


    pygame.draw.rect(
        screen,
        (128, 0, 128),
        undo_button_rect
    )

    screen.blit(
        font.render(
            "Undo",
            True,
            (255, 255, 255)
        ),
        undo_button_rect.move(35, 10)
    )


    pygame.draw.rect(
        screen,
        (0, 0, 255),
        hint_button_rect
    )

    screen.blit(
        font.render(
            "Hint",
            True,
            (255, 255, 255)
        ),
        hint_button_rect.move(35, 10)
    )


    pygame.draw.rect(
        screen,
        (255, 215, 0)
        if not paused
        else (255, 140, 0),
        pause_button_rect
    )

    screen.blit(
        font.render(
            "Pause" if not paused else "Resume",
            True,
            (0, 0, 0)
        ),
        pause_button_rect.move(30, 10)
    )


    pygame.draw.rect(
        screen,
        (0, 128, 128),
        add_tube_button_rect
    )

    screen.blit(
        font.render(
            "Add Tube",
            True,
            (255, 255, 255)
        ),
        add_tube_button_rect.move(25, 10)
    )


    pygame.draw.rect(
        screen,
        (70, 70, 70)
        if dark_mode
        else (180, 180, 180),
        toggle_theme_button_rect
    )

    screen.blit(
        font.render(
            "Toggle Theme",
            True,
            (255, 255, 255)
            if dark_mode
            else (0, 0, 0)
        ),
        toggle_theme_button_rect.move(15, 10)
    )




def draw_back_button():

    pygame.draw.rect(
        screen,
        (100, 100, 100),
        back_button_rect
    )

    pygame.draw.polygon(
        screen,
        (255, 255, 255),
        [
            (
                back_button_rect.x + 15,
                back_button_rect.y + 12
            ),
            (
                back_button_rect.x + 30,
                back_button_rect.y + 5
            ),
            (
                back_button_rect.x + 30,
                back_button_rect.y + 19
            )
        ]
    )



def save_game(
    tubes,
    selected,
    win,
    game_over,
    time_passed,
    moves_left,
    paused
):

    global saved_game_state

    tubes_data = [
        tube.balls.copy()
        for tube in tubes
    ]

    tubes_pos = [
        (tube.rect.x, tube.rect.y)
        for tube in tubes
    ]

    saved_game_state = {

        "tubes_data": tubes_data,

        "tubes_pos": tubes_pos,

        "selected_index":
            tubes.index(selected)
            if selected in tubes
            else None,

        "win": win,

        "game_over": game_over,

   
        "time_passed": time_passed,

        "moves_left": moves_left,

        "paused": paused
    }




def load_game():

    global saved_game_state

    if saved_game_state is None:
        return None

    tubes = []

    for i, balls in enumerate(
        saved_game_state["tubes_data"]
    ):

        x, y = saved_game_state["tubes_pos"][i]

        t = Tube(x, y)

        t.balls = balls.copy()

        tubes.append(t)


    selected_index = saved_game_state.get(
        "selected_index"
    )

    selected = None

    if (
        selected_index is not None
        and 0 <= selected_index < len(tubes)
    ):

        selected = tubes[selected_index]


    win = saved_game_state["win"]

    game_over = saved_game_state["game_over"]

    time_passed = saved_game_state.get(
        "time_passed",
        0
    )

    moves_left = saved_game_state["moves_left"]

    paused = saved_game_state.get(
        "paused",
        False
    )


    return (
        tubes,
        selected,
        win,
        game_over,
        time_passed,
        moves_left,
        paused
    )




def find_hint(tubes):

    for i, from_tube in enumerate(tubes):

        if from_tube.is_empty():
            continue

        color = from_tube.top_color()

        for j, to_tube in enumerate(tubes):

            if (
                i != j
                and to_tube.can_receive(color)
            ):

                return (
                    from_tube,
                    to_tube
                )

    return None


def reposition_tubes(tubes):

    margin = 20

    n = len(tubes)

    spacing = (
        SCREEN_WIDTH
        - n * TUBE_WIDTH
        - 2 * margin
    ) // max(n - 1, 1)

    for i, tube in enumerate(tubes):

        tube.rect.x = (
            margin
            + i * (TUBE_WIDTH + spacing)
        )

        tube.rect.y = (
            SCREEN_HEIGHT
            - TUBE_HEIGHT
            - 40
        )



def main_page():

    global saved_game_state

    start_button_rect = pygame.Rect(
        SCREEN_WIDTH // 2 - 100,
        SCREEN_HEIGHT // 2,
        200,
        60
    )

    continue_button_rect = pygame.Rect(
        SCREEN_WIDTH // 2 - 110,
        SCREEN_HEIGHT // 2 + 80,
        100,
        50
    )

    restart_button_rect = pygame.Rect(
        SCREEN_WIDTH // 2 + 10,
        SCREEN_HEIGHT // 2 + 80,
        100,
        50
    )


    while True:

        clock.tick(FPS)

        bg_color = (
            BACKGROUND_COLOR_DARK
            if dark_mode
            else BACKGROUND_COLOR_LIGHT
        )

        screen.fill(bg_color)


        title_text = large_font.render(
            "Ball Sort Puzzle",
            True,
            (255, 255, 255)
            if dark_mode
            else (0, 0, 0)
        )

        screen.blit(
            title_text,
            title_text.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    SCREEN_HEIGHT // 4
                )
            )
        )


      

        pygame.draw.rect(
            screen,
            (0, 200, 0),
            start_button_rect
        )

        screen.blit(
            font.render(
                "Start",
                True,
                (255, 255, 255)
            ),
            start_button_rect.move(75, 15)
        )


      

        if saved_game_state is not None:

            pygame.draw.rect(
                screen,
                (0, 100, 200),
                continue_button_rect
            )

            screen.blit(
                font.render(
                    "Continue",
                    True,
                    (255, 255, 255)
                ),
                continue_button_rect.move(10, 10)
            )


            pygame.draw.rect(
                screen,
                (200, 0, 0),
                restart_button_rect
            )

            screen.blit(
                font.render(
                    "Restart",
                    True,
                    (255, 255, 255)
                ),
                restart_button_rect.move(20, 10)
            )


        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()

                return False


            elif event.type == pygame.MOUSEBUTTONDOWN:

                if start_button_rect.collidepoint(
                    event.pos
                ):

                    
                    saved_game_state = None

                    return True


                elif (
                    saved_game_state is not None
                    and continue_button_rect.collidepoint(
                        event.pos
                    )
                ):

              
                    return "continue"


                elif (
                    saved_game_state is not None
                    and restart_button_rect.collidepoint(
                        event.pos
                    )
                ):

                  
                    saved_game_state = None

                    return True


        pygame.display.flip()




def main_game(
    tubes=None,
    selected=None,
    win=False,
    game_over=False,
    time_passed=0,
    moves_left=MAX_MOVES,
    paused=False
):

    global hint_pair
    global dark_mode
    global history
    global win_alpha
    global confetti_particles


 

    if tubes is None:

        tubes = create_game()

        selected = None

        win = False

        game_over = False

        time_passed = 0

        moves_left = MAX_MOVES

        paused = False


    
    history = []

    hint_pair = None

    win_alpha = 0

    confetti_particles = []


    history.append(
        clone_tubes(tubes)
    )



 
    frozen_time = time_passed


    run_start_ticks = pygame.time.get_ticks()


    while True:

        clock.tick(FPS)


        

        if (
            not paused
            and not win
            and not game_over
        ):

            current_time = (
                frozen_time
                + (
                    pygame.time.get_ticks()
                    - run_start_ticks
                )
            )

            time_passed = current_time

        else:

   
            time_passed = frozen_time




        if dark_mode:

            bg_color = BACKGROUND_COLOR_DARK

            text_color = (255, 255, 255)

        else:

            bg_color = BACKGROUND_COLOR_LIGHT

            text_color = (0, 0, 0)


        screen.fill(bg_color)




        for tube in tubes:

            tube.draw(
                screen,
                is_selected=(tube == selected)
            )




        draw_buttons(paused)

        draw_back_button()



        moves_text = font.render(
            f"Moves Left: {moves_left}",
            True,
            text_color
        )

        screen.blit(
            moves_text,
            (10, 10)
        )



        time_left_ms = max(
            0,
            MAX_TIME - time_passed
        )

        time_left_sec = time_left_ms // 1000


        time_text = font.render(
            f"Time Left: {time_left_sec}s",
            True,
            text_color
        )

        screen.blit(
            time_text,
            (SCREEN_WIDTH - 170, 10)
        )


   
        if hint_pair:

            tube_from, tube_to = hint_pair

            glow_color = (255, 255, 0)

            pygame.draw.rect(
                screen,
                glow_color,
                tube_from.rect.inflate(12, 12),
                4
            )

            pygame.draw.rect(
                screen,
                glow_color,
                tube_to.rect.inflate(12, 12),
                4
            )




        if (
            all(
                tube.is_completed()
                or tube.is_empty()
                for tube in tubes
            )
            and not win
        ):

            win = True

            # Παγώνουμε τον χρόνο ακριβώς στη νίκη.
            frozen_time = time_passed

            for _ in range(100):

                confetti_particles.append(
                    ConfettiParticle()
                )




        if win:

            win_alpha = min(
                win_alpha + 5,
                255
            )

            win_surface = pygame.Surface(
                (
                    SCREEN_WIDTH,
                    SCREEN_HEIGHT
                ),
                pygame.SRCALPHA
            )

            win_surface.fill(
                (
                    0,
                    0,
                    0,
                    int(win_alpha / 2)
                )
            )

            screen.blit(
                win_surface,
                (0, 0)
            )


            win_text = large_font.render(
                "You Win!",
                True,
                (255, 255, 255)
            )

            screen.blit(
                win_text,
                win_text.get_rect(
                    center=(
                        SCREEN_WIDTH // 2,
                        SCREEN_HEIGHT // 2
                    )
                )
            )


            for p in confetti_particles:

                p.update()

                p.draw(screen)




        if (
            moves_left <= 0
            or time_left_ms <= 0
        ) and not win:

            game_over = True

            frozen_time = time_passed

            over_text = large_font.render(
                "You Lose!",
                True,
                (255, 0, 0)
            )

            screen.blit(
                over_text,
                over_text.get_rect(
                    center=(
                        SCREEN_WIDTH // 2,
                        SCREEN_HEIGHT // 2
                    )
                )
            )



        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                # Αποθηκεύουμε τον ακριβή χρόνο.
                save_game(
                    tubes,
                    selected,
                    win,
                    game_over,
                    time_passed,
                    moves_left,
                    paused
                )

                pygame.quit()

                return False


            elif event.type == pygame.MOUSEBUTTONDOWN:

                pos = event.pos



                if paused:

                    # RESET
                    if reset_button_rect.collidepoint(pos):

                        tubes = create_game(
                            len(tubes)
                        )

                        selected = None

                        win = False

                        game_over = False

                        moves_left = MAX_MOVES

                        time_passed = 0

                        frozen_time = 0

                        run_start_ticks = (
                            pygame.time.get_ticks()
                        )

                        paused = False

                        history.clear()

                        history.append(
                            clone_tubes(tubes)
                        )

                        hint_pair = None


                    
                    elif pause_button_rect.collidepoint(pos):

                     
                        frozen_time = time_passed

                        run_start_ticks = (
                            pygame.time.get_ticks()
                        )

                        paused = False


                    elif undo_button_rect.collidepoint(pos):

                        pass


                    elif hint_button_rect.collidepoint(pos):

                        pass


                    elif add_tube_button_rect.collidepoint(pos):

                        pass


                    elif toggle_theme_button_rect.collidepoint(pos):

                        dark_mode = not dark_mode



                else:


                    if reset_button_rect.collidepoint(pos):

                        tubes = create_game(
                            len(tubes)
                        )

                        selected = None

                        win = False

                        game_over = False

                        moves_left = MAX_MOVES

                        time_passed = 0

                        frozen_time = 0

                        run_start_ticks = (
                            pygame.time.get_ticks()
                        )

                        paused = False

                        history.clear()

                        history.append(
                            clone_tubes(tubes)
                        )

                        hint_pair = None



                    elif undo_button_rect.collidepoint(pos):

                        if len(history) > 1:

                            history.pop()

                            tubes = clone_tubes(
                                history[-1]
                            )

                            selected = None

                            hint_pair = None

                            if moves_left < MAX_MOVES:

                                moves_left += 1


              
                    elif hint_button_rect.collidepoint(pos):

                        hint_pair = find_hint(
                            tubes
                        )


                    elif pause_button_rect.collidepoint(pos):

                        frozen_time = (
                            frozen_time
                            + (
                                pygame.time.get_ticks()
                                - run_start_ticks
                            )
                        )

                        time_passed = frozen_time

                        paused = True


            

                    elif add_tube_button_rect.collidepoint(pos):

                        if len(tubes) < 10:

                            tubes.append(
                                Tube(0, 0)
                            )

                            reposition_tubes(
                                tubes
                            )



                    elif toggle_theme_button_rect.collidepoint(pos):

                        dark_mode = not dark_mode


    

                    elif back_button_rect.collidepoint(pos):

                      

                        if not win and not game_over:

                            time_passed = (
                                frozen_time
                                + (
                                    pygame.time.get_ticks()
                                    - run_start_ticks
                                )
                            )

                       
                        save_game(
                            tubes,
                            selected,
                            win,
                            game_over,
                            time_passed,
                            moves_left,
                            paused
                        )

                       
                        return True


                    else:

                        for tube in tubes:

                            if tube.rect.collidepoint(pos):

                      

                                if selected is None:

                                    if not tube.is_empty():

                                        selected = tube

                                        hint_pair = None



                                else:

                                    if tube == selected:

                                        selected = None


                                 

                                    else:

                                        top_color = (
                                            selected.top_color()
                                        )

                                        if tube.can_receive(
                                            top_color
                                        ):

                                            history.append(
                                                clone_tubes(
                                                    tubes
                                                )
                                            )

                                            if len(history) > 20:

                                                history.pop(0)


                                            color = (
                                                selected.remove_ball()
                                            )

                                            tube.add_ball(
                                                color
                                            )

                                            moves_left -= 1

                                            selected = None

                                            hint_pair = None

                                break


        pygame.display.flip()



def main():

    while True:

        result = main_page()


 
        if result is True:

            main_game()


        elif result == "continue":

            loaded = load_game()

            if loaded:

                (
                    tubes,
                    selected,
                    win,
                    game_over,
                    time_passed,
                    moves_left,
                    paused
                ) = loaded

                main_game(
                    tubes,
                    selected,
                    win,
                    game_over,
                    time_passed,
                    moves_left,
                    paused
                )

            else:

                main_game()


 
        else:

            break



if __name__ == "__main__":

    main()
