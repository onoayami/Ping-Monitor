import rumps
class TestApp(rumps.App):
    def __init__(self):
        super(TestApp, self).__init__("App Name", title="🌀")
        self.mode = "title"

    @rumps.timer(2)
    def update(self, _):
        if self.mode == "title":
            self.icon = "up1down1.png"
            self.title = None
            self.mode = "icon"
            print("Set mode to icon -> Title is:", repr(self.title), "Icon is:", repr(self.icon))
        else:
            self.icon = None
            self.title = "🌀"
            self.mode = "title"
            print("Set mode to title -> Title is:", repr(self.title), "Icon is:", repr(self.icon))

if __name__ == "__main__":
    TestApp().run()
