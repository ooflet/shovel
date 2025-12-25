import time
from components.st7735 import TFT
from ui.framebuffer import UIFrameBuffer

class UICore:
    def __init__(self, sprig):
        self.mode = "framebuffer"
        self.sprig = sprig
        self.tft = sprig.display.tft
        self.display = sprig.display
        self.framebuffer: UIFrameBuffer = UIFrameBuffer()
        self.components = []

    def draw_to_display(self):
        # calls get sent directly to the display
        # less memory, but can flicker or look jittery
        self.mode = "display"
        self.framebuffer = self.display

    def draw_to_framebuffer(self):
        # calls get sent to a framebuffer before reaching the display
        # more memory consumed, but less display artifacts
        self.mode = "framebuffer"
        self.framebuffer = UIFrameBuffer()

    def get_group(self, name, components=None):
        if components is None:
            components = self.components

        for group in components:
            if group["type"] == "group":
                if group["name"] == name:
                    return group
                else:
                    self.get_group(name, group["components"])
        return False

    def create_component(self, name, type, attributes, group=None):
        component = {"name": name, "type": type, "attributes": attributes}
        if group:
            group["components"].append(component)
        else:
            self.components.append(component)

    def create_component_group(self, name):
        self.components.append({"name": name, "type": "group", "components": []})
        return self.components[-1]

    def edit_component_attribute(self, name, attribute, value, components=None):
        if components == None:
            components = self.components

        print(components)
        
        for component in components:
            if component["type"] == "group":
                self.edit_component_attribute(name, attribute, value, components=component["components"])

            if component["name"] == name:
                component["attributes"][attribute] = value
                return

    def edit_group_attribute(self, name, attribute, value, components=None):
        for group in components:
            if group["type"] == "group":
                if group["name"] == name:
                    for component in group["components"]:
                        component["attributes"][attribute] = value
                else:
                    self.edit_component_attribute(name, attribute, value, component["components"])

    def delete_component(self, name, components=None):
        if components == None:
            components = self.components
        
        for component in components:
            if component["type"] == "group":
                self.delete_component(name, component["components"])

            if component["name"] == name:
                components.pop(components.index(component))
                return
            
    def delete_group(self, group):
        self.components.pop(self.components.index(group))

    def clear_components(self):
        self.components.clear()

    def draw(self, components=None, pos=None, rect=None):
        if components == None:
            components = self.components
        # draw elements to framebuffer from components list
        exclusive_draw_mode = False
 
        if pos and rect is not None:
            exclusive_draw_mode = True
            # clear everything inside the area
            self.framebuffer.draw_rect(
                pos[0], 
                pos[1], 
                rect[0], 
                rect[1], 
                "white"
            )

        for component in components:
            if component["type"] == "group":
                self.draw(component["components"], pos, rect)
                continue

            attributes = component["attributes"]
            
            if pos and rect is not None:
                if attributes["x"] < pos[0] or attributes["y"] < pos[1]:
                    continue

            if component["type"] == "image":
                if exclusive_draw_mode:
                    # don't draw anything that goes outside of the redraw area
                    if attributes["width"] > rect[0] or attributes["height"] > rect[1]:
                        continue
                self.framebuffer.draw_image(
                    attributes["path"], 
                    attributes["x"], 
                    attributes["y"], 
                    attributes["width"], 
                    attributes["height"]
                )
            elif component["type"] == "text":
                self.framebuffer.draw_text(
                    attributes["string"], 
                    attributes["x"], 
                    attributes["y"], 
                    attributes["color"], 
                    attributes.get("bg_color"),
                    size=attributes.get("size"),
                    nowrap=attributes.get("no_wrap"),
                )
            elif component["type"] == "rect":
                if exclusive_draw_mode:
                    # don't draw anything that goes outside of the redraw area
                    if attributes["width"] < rect[0] or attributes["height"] < rect[1]:
                        continue
                self.framebuffer.draw_rect(
                    attributes["x"], 
                    attributes["y"], 
                    attributes["width"], 
                    attributes["height"], 
                    attributes["color"]
                )
            elif component["type"] == "hline":
                if exclusive_draw_mode:
                    # don't draw anything that goes outside of the redraw area
                    if attributes["width"] < rect[0]:
                        continue
                self.framebuffer.draw_horizontal_line(
                    attributes["x"], 
                    attributes["y"], 
                    attributes["width"],
                    attributes["color"]
                )

    def update(self, pos=None, rect=None, skip_draw=False, framebuffer=None):
        if framebuffer is None:
            framebuffer = self.framebuffer

        if skip_draw is not True:
            self.draw(pos=pos, rect=rect)

        if self.mode == "display":
            return

        #self.tft._setwindowloc(pos, rect)
        self.tft._writedata(framebuffer.buf)

    def show_popup(self, text):
        self.framebuffer.fill("gray")
        self.framebuffer.draw_image("popup.bin", 30, 32, 100, 64)
        self.framebuffer.draw_text("MESSAGE", 40, 40, "gray", "white")
        if len(text) > 13:
            self.framebuffer.draw_text(text[:13], 40, 55, "black", "white")
            self.framebuffer.draw_text(text[13:], 40, 65, "black", "white")
        else:
            self.framebuffer.draw_text(text[:13], 40, 55, "black", "white")
        self.framebuffer.draw_text("YES", 53, 84, "black", "white")
        self.framebuffer.draw_text("NO", 105, 84, "black", "white")
            
        self.update(skip_draw=True)

        while True:
            if self.sprig.get_button("L"):
                self.update()
                return True
            elif self.sprig.get_button("K"):
                self.update()
                return False
            time.sleep(0.01)

    def show_message(self, text):
        self.framebuffer.fill("gray")
        self.framebuffer.draw_image("message.bin", 30, 32, 100, 64)
        self.framebuffer.draw_text("MESSAGE", 40, 40, "gray", "white")
        if len(text) > 13:
            self.framebuffer.draw_text(text[:13], 40, 55, "black", "white")
            self.framebuffer.draw_text(text[13:], 40, 65, "black", "white")
        else:
            self.framebuffer.draw_text(text[:13], 40, 55, "black", "white")
        self.framebuffer.draw_text("OK", 75, 84, "black", "white")

        self.update(skip_draw=True)

        while True:
            if self.sprig.get_button("L"):
                self.update()
                return
            time.sleep(0.01)

    def update_progress(self, current_step, total_step):
        self.tft.hline((40, 85), 80 * (current_step / total_step), self.framebuffer.color_map["accent"])

    def show_progress(self, text):
        self.framebuffer.fill("gray")
        self.framebuffer.draw_image("box.bin", 30, 32, 100, 64)
        self.framebuffer.draw_text("RUNNING", 40, 40, "gray", "white")
        self.framebuffer.draw_text(text[:13], 40, 55, "black", "white")
        self.framebuffer.draw_horizontal_line(40, 85, 80, "gray")
        self.update_progress(0, 10)
        self.update(skip_draw=True)