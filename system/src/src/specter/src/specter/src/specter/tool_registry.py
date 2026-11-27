class ToolRegistry:
    def __init__(self):
        self._tools = {}

    def register(self, name, function):
        if not callable(function):
            raise TypeError(
                "Registered tool must be callable."
            )

        if name in self._tools:
            raise ValueError(
                f"Tool already registered: {name}"
            )

        self._tools[name] = function

    def get(self, name):
        if name not in self._tools:
            raise KeyError(
                f"Unknown assessment tool: {name}"
            )

        return self._tools[name]

    def list_tools(self):
        return sorted(self._tools.keys())
