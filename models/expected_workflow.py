from dataclasses import dataclass


@dataclass
class ExpectedWorkflow:
    statuses: list[str]

    def __post_init__(self):
        if len(self.statuses) < 2:
            raise ValueError("Workflow must contain at least two statuses.")

        if any(not status.strip() for status in self.statuses):
            raise ValueError("Status names must not be empty.")

        if len(set(self.statuses)) != len(self.statuses):
            raise ValueError("Workflow must not contain duplicate statuses.")

    @property
    def final_status(self) -> str:
        return self.statuses[-1]