import pygame
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from .config import settings
from .auth import register_user, authenticate_user


Color = Tuple[int, int, int]

WHITE: Color = (255, 255, 255)
BLACK: Color = (0, 0, 0)
GRAY: Color = (200, 200, 200)
DARK_GRAY: Color = (50, 50, 50)
RED: Color = (220, 70, 70)
GREEN: Color = (70, 180, 90)
BLUE: Color = (80, 120, 220)


class InputField:
    def __init__(self, rect: pygame.Rect, font: pygame.font.Font, placeholder: str = "", password: bool = False):
        self.rect = rect
        self.font = font
        self.placeholder = placeholder
        self.password = password
        self.text = ""
        self.active = False

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                pass
            else:
                if len(event.unicode) == 1 and 32 <= ord(event.unicode) <= 126:
                    self.text += event.unicode

    def draw(self, surface: pygame.Surface):
        # Box
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=6)
        pygame.draw.rect(surface, BLUE if self.active else GRAY, self.rect, 2, border_radius=6)
        # Text
        display_text = self.text if not self.password else ("*" * len(self.text))
        if not self.text and self.placeholder:
            txt_surf = self.font.render(self.placeholder, True, GRAY)
        else:
            txt_surf = self.font.render(display_text, True, BLACK)
        surface.blit(txt_surf, (self.rect.x + 10, self.rect.y + (self.rect.h - txt_surf.get_height()) // 2))

    def get_value(self) -> str:
        return self.text.strip()


class Button:
    def __init__(self, rect: pygame.Rect, font: pygame.font.Font, label: str, bg: Color = BLUE):
        self.rect = rect
        self.font = font
        self.label = label
        self.bg = bg

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

    def draw(self, surface: pygame.Surface):
        pygame.draw.rect(surface, self.bg, self.rect, border_radius=6)
        pygame.draw.rect(surface, DARK_GRAY, self.rect, 2, border_radius=6)
        txt_surf = self.font.render(self.label, True, WHITE)
        surface.blit(txt_surf, (self.rect.centerx - txt_surf.get_width() // 2, self.rect.centery - txt_surf.get_height() // 2))


def run_login_ui(db: Session) -> Optional[int]:
    """
    Render a login/register UI. Returns the authenticated user's id, or None if canceled.
    """
    pygame.init()
    screen = pygame.display.set_mode((settings.screen_width, settings.screen_height))
    pygame.display.set_caption("Granja Financiera - Iniciar sesión")
    clock = pygame.time.Clock()

    font_title = pygame.font.SysFont(None, 48)
    font = pygame.font.SysFont(None, 28)
    font_small = pygame.font.SysFont(None, 22)

    # Layout
    panel_w, panel_h = 520, 420
    panel_rect = pygame.Rect((settings.screen_width - panel_w) // 2, (settings.screen_height - panel_h) // 2, panel_w, panel_h)

    username_field = InputField(pygame.Rect(panel_rect.x + 40, panel_rect.y + 100, panel_w - 80, 42), font, "Usuario")
    password_field = InputField(pygame.Rect(panel_rect.x + 40, panel_rect.y + 160, panel_w - 80, 42), font, "Contraseña", password=True)
    confirm_field = InputField(pygame.Rect(panel_rect.x + 40, panel_rect.y + 220, panel_w - 80, 42), font, "Confirmar contraseña (registro)", password=True)

    btn_login = Button(pygame.Rect(panel_rect.x + 40, panel_rect.y + 280, 200, 46), font, "Iniciar sesión")
    btn_register = Button(pygame.Rect(panel_rect.x + panel_w - 240, panel_rect.y + 280, 200, 46), font, "Registrarse", bg=GREEN)

    error_message: Optional[str] = None
    info_message: Optional[str] = None
    mode_register = False  # toggled when using register button

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                return None

            username_field.handle_event(event)
            password_field.handle_event(event)
            confirm_field.handle_event(event)

            if btn_login.handle_event(event):
                # Login flow
                error_message = None
                info_message = None
                u = username_field.get_value()
                p = password_field.get_value()
                if not u or not p:
                    error_message = "Completa usuario y contraseña."
                else:
                    user = authenticate_user(db, u, p)
                    if user is None:
                        error_message = "Credenciales inválidas."
                    else:
                        pygame.quit()
                        return user.id

            if btn_register.handle_event(event):
                # Register flow
                error_message = None
                info_message = None
                u = username_field.get_value()
                p1 = password_field.get_value()
                p2 = confirm_field.get_value()
                if not u or not p1 or not p2:
                    error_message = "Completa todos los campos para registrarte."
                elif p1 != p2:
                    error_message = "Las contraseñas no coinciden."
                elif len(p1) < 6:
                    error_message = "La contraseña debe tener al menos 6 caracteres."
                else:
                    try:
                        user = register_user(db, u, p1)
                        info_message = "Usuario creado. Ahora puedes iniciar sesión."
                        # clear only passwords
                        password_field.text = ""
                        confirm_field.text = ""
                    except ValueError as e:
                        error_message = str(e)

        # Draw
        screen.fill((135, 206, 235))  # sky blue background
        pygame.draw.rect(screen, WHITE, panel_rect, border_radius=12)
        pygame.draw.rect(screen, DARK_GRAY, panel_rect, 2, border_radius=12)

        title_surf = font_title.render("Granja Financiera", True, DARK_GRAY)
        screen.blit(title_surf, (panel_rect.centerx - title_surf.get_width() // 2, panel_rect.y + 24))

        # Labels
        label_user = font_small.render("Usuario", True, DARK_GRAY)
        label_pass = font_small.render("Contraseña", True, DARK_GRAY)
        label_conf = font_small.render("Confirmar contraseña (para registro)", True, DARK_GRAY)
        screen.blit(label_user, (username_field.rect.x, username_field.rect.y - 18))
        screen.blit(label_pass, (password_field.rect.x, password_field.rect.y - 18))
        screen.blit(label_conf, (confirm_field.rect.x, confirm_field.rect.y - 18))

        username_field.draw(screen)
        password_field.draw(screen)
        confirm_field.draw(screen)

        btn_login.draw(screen)
        btn_register.draw(screen)

        # Messages
        if error_message:
            err = font.render(error_message, True, RED)
            screen.blit(err, (panel_rect.x + 40, panel_rect.y + panel_h - 120))
        elif info_message:
            inf = font.render(info_message, True, BLUE)
            screen.blit(inf, (panel_rect.x + 40, panel_rect.y + panel_h - 120))

        hint = font_small.render("ESC para salir", True, DARK_GRAY)
        screen.blit(hint, (panel_rect.x + panel_w - hint.get_width() - 16, panel_rect.y + panel_h - 28))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    return None
