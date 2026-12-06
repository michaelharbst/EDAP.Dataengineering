from datetime import datetime, timedelta, timezone
from math import exp, log
from random import Random

from models.change_event_data import ChangeEventData
from models.project_data import ProjectData
from models.work_item_data import WorkItemData

def generate_duration(rng: Random, median: float, sigma: float) -> float:
    """
    Generate a duration value based on a log-normal distribution.

    Args:
        rng (Random): A random number generator instance.
        median (float): The median value of the distribution.
        sigma (float): The standard deviation of the distribution.

    Returns:
        float: A randomly generated duration value.
    """
    # Calculate the mean of the underlying normal distribution
   #  mu = log(median)

    # Generate a random value from a normal distribution
    # normal_value = rng.normalvariate(mu, sigma)

    # Convert the normal value to a log-normal value
    # duration = exp(normal_value)

    return rng.lognormvariate(log(median), sigma)


    """
    Generate a synthetic work item and its associated events.

    Args:
        rng (Random): A random number generator instance.
        project_key (str): The key of the project.
        item_number (int): The item number.
        created_at (datetime): The creation timestamp of the work item.
        review_median (float): The median duration for the review phase.

    Returns:
        tuple: A tuple containing the generated work item and its events.
    """
    # Generate a synthetic work item
def generate_work_item(rng: Random, project_key: str, item_number: int,
                       created_at: datetime, review_median: float,
                       completed: bool = True, skip_review: bool = False,
                       priority: str = "Medium"
                       ) -> tuple[WorkItemData, list[ChangeEventData]]:

    issue_id = f"{project_key}-{item_number}"

    priority_factors = {
        "Highest": 0.4,
        "High": 0.7,
        "Medium": 1.0,
        "Low": 1.5,
        "Lowest": 2.0
    }

    factor = priority_factors[priority]

    statuses = [
        ("1", "To Do"),
        ("2", "In Progress"),
        ("3", "In Review"),
        ("4", "Done")
    ]

    medians = [3.0 * factor, 4.0, review_median * factor]

    if skip_review:
        del statuses[2]
        del medians[2]

    if not completed:
        statuses = statuses[:2]
        medians = medians[:1]

    current_time = created_at
    events: list[ChangeEventData] = []

    for i, median in enumerate(medians):
        duration = generate_duration(rng, median, sigma=0.5)
        current_time += timedelta(days=duration)

        from_id, from_name = statuses[i]
        to_id, to_name = statuses[i + 1]

        events.append(ChangeEventData(
            jira_issue_id=issue_id,
            jira_changelog_id=f"{issue_id}-{i + 1}",
            change_index=0, changed_at=current_time,
            field_id="status", field_name="status",
            from_value_id=from_id, from_value=from_name,
            to_value_id=to_id, to_value=to_name
        ))

    status_id, status_name = statuses[-1]

    work_item = WorkItemData(
        jira_issue_id=issue_id, jira_issue_key=issue_id,
        jira_project_id=project_key,
        summary=f"Synthetic work item {item_number}",
        issue_type="Story",
        status_id=status_id, status_name=status_name,
        resolution_id="1" if completed else None,
        resolution_name="Done" if completed else None,
        priority=priority,
        created_at=created_at, updated_at=current_time,
        resolved_at=current_time if completed else None,
        story_points=None
    )

    return work_item, events

def generate_project(project_key: str, project_name: str,
                     item_count: int, review_median: float,
                     open_probability: float, skip_review_probability: float,
                     seed: int
                     ) -> tuple[ProjectData, list[WorkItemData], list[ChangeEventData]]:

    rng = Random(seed)
    start_date = datetime(2026, 1, 1, tzinfo=timezone.utc)

    project = ProjectData(project_key, project_key, project_name)
    work_items: list[WorkItemData] = []
    change_events: list[ChangeEventData] = []

    for i in range(1, item_count + 1):
        created_at = start_date + timedelta(days=rng.uniform(0, 300))

        priority = rng.choices(
            ["Highest", "High", "Medium", "Low", "Lowest"],
            weights=[5, 20, 50, 20, 5]
        )[0]

        work_item, events = generate_work_item(
            rng, project_key, i, created_at, review_median,
            completed=rng.random() >= open_probability,
            skip_review=rng.random() < skip_review_probability,
            priority=priority
        )

        work_items.append(work_item)
        change_events.extend(events)

    return project, work_items, change_events