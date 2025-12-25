# Launcher Application
import time
import os

class Launcher:
    def __init__(self, sprig):
        self.sprig = sprig
        self.ui = sprig.ui
        self.framebuffer = sprig.ui.framebuffer
        self.sd_connected = False
        self.games = []
        self.selection_index = 0

    def update_game_list(self):
        self.ui.delete_group(self.games_list) 
        self.games_list = self.ui.create_component_group("gamelist")
        if self.sd_connected:
            if self.games is []:
                self.ui.create_component(
                    "no_game_text",
                    "text",
                    {
                        "x": 70,
                        "y": 65,
                        "string": "No games :(",
                        "color": "black",
                        "bg_color": "white"
                    },
                    self.games_list
                )
                return
            for index, game in enumerate(self.games):
                if index > 4:
                    return
                self.ui.create_component(
                    "listing_text",
                    "text",
                    {
                        "x": 35,
                        "y": ((index + 1) * 20) + 4,
                        "string": game[:18],
                        "color": "black",
                        "bg_color": "white",
                    },
                    self.games_list
                )
                # if index != 4:
                #     self.ui.create_component(
                #         "listing_divider",
                #         "hline",
                #         {
                #             "x": 30,
                #             "y": (index + 1) * 20 + 17,
                #             "width": 125,
                #             "color": "gray"
                #         },
                #         self.games_list
                #     )
                if index == self.selection_index:
                    self.show_listing_highlight(index, game[:18])
        else:
            self.ui.create_component(
                "no_sd_text",
                "text",
                {
                    "x": 65,
                    "y": 65,
                    "string": "No SD card",
                    "color": "black",
                    "bg_color": "white"
                },
                self.games_list
            )

    def show_listing_highlight(self, index, game):
        self.ui.create_component(
            "menu_list_item",
            "image",
            {
                "path": "launcher/menu_listing.bin",
                "x": 30,
                "y": (index + 1) * 20,
                "width": 125,
                "height": 17,
            },
            self.games_list
        )
        self.ui.create_component(
            "listing_text",
            "text",
            {
                "x": 35,
                "y": ((index + 1) * 20) + 4,
                "string": game,
                "color": "white",
                "bg_color": "darkgray",
            },
            self.games_list
        )

    def draw_static(self):
        launcher_group = self.ui.create_component_group("launcher")
        self.ui.create_component(
            "menu_bg",
            "image",
            {
                "path": "launcher/menu.bin",
                "x": 0,
                "y": 0,
                "width": 160,
                "height": 128,
            },
            launcher_group
        )
        self.ui.create_component(
            "menu_sidebar_btn",
            "image",
            {
                "path": "launcher/menu_sidebar_btn.bin",
                "x": 4,
                "y": 27,
                "width": 17,
                "height": 17,
            },
            launcher_group
        )
        self.ui.create_component(
            "menu_topbar",
            "rect",
            {
                "x": 26,
                "y": 0,
                "width": 134,
                "height": 15,
                "color": "darkgray",
            },
            launcher_group
        )
        self.ui.create_component(
            "menu_topbar_title",
            "text",
            {
                "x": 35,
                "y": 4,
                "string": "GAMES",
                "color": "white",
                "bg_color": "darkgray",
            },
            launcher_group
        )
        self.games_list = self.ui.create_component_group("gamelist")

    def run(self):
        self.ui.clear_components()
        self.draw_static()
        if "sd" in os.listdir("/") and "games" in os.listdir("/sd"):
            self.sd_connected = True
            self.games = os.listdir("/sd/games")
        self.update_game_list()
        self.ui.update()
        while True:
            sd_check = self.sprig.sd.check_for_card()
            if sd_check is False and self.sd_connected is True:
                if "sd" in os.listdir("/"):
                    os.umount("/sd")
                self.sd_connected = False
                self.games = []
                self.update_game_list()
                self.ui.update()
            elif sd_check is True and self.sd_connected is False:
                usable = self.sprig.check_sd(self.sprig.load_sd())
                if usable and "games" in os.listdir("/sd"):
                    self.games = os.listdir("/sd/games")
                self.sprig.set_spi_mode("display")
                self.sd_connected = True
                self.update_game_list()
                self.ui.update()

            if self.sprig.get_button("W"):
                print("w")
                if self.selection_index > 0:
                    self.selection_index -= 1
                    print(self.selection_index)
                    self.update_game_list()
                    self.ui.update(pos=(26, 15), rect=(135, 110))
                time.sleep(0.15)

            elif self.sprig.get_button("S"):
                print("s")
                if self.selection_index < len(self.games) - 1:
                    self.selection_index += 1
                    print(self.selection_index)
                    self.update_game_list()
                    self.ui.update(pos=(26, 15), rect=(135, 110))
                time.sleep(0.15)

            time.sleep(0.05)

