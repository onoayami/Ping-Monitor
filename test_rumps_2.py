import rumps
import time

class TestApp(rumps.App):
    def __init__(self):
        super(TestApp, self).__init__("🌀")
        self.mode = "title"

    @rumps.timer(2)
    def update(self, _):
        if self.mode == "title":
            self.title = None
            self.icon = "up1down1.png"
            self.mode = "icon"
            print("Set mode to icon -> Title is:", repr(self.title), "Icon is:", repr(self.icon))
        else:
            self.title = "🌀"
            self.icon = None
            self.mode = "title"
            print("Set mode to title -> Title is:", repr(self.title), "Icon is:", repr(self.icon))

if __name__ == "__main__":
    TestApp().run()
