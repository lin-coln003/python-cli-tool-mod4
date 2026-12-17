
import argparse
import logging
import sys

from manager import Manager


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def add_user(manager, args):
    user = manager.add_user(args.name, args.role)
    print(f"User created: {user.name} (ID: {user.id}, Role: {user.role})")


def add_project(manager, args):
    project = manager.add_project(
        args.user,
        args.title,
        args.description
    )
    print(
        f"Project created: {project.title} "
        f"(ID: {project.id}, Owner ID: {project.user_id})"
    )


def add_task(manager, args):
    task = manager.add_task(args.project, args.title)
    print(
        f"Task created: {task.title} "
        f"(ID: {task.id}, Status: {task.status})"
    )


def list_users(manager, args):
    users = manager.list_users()

    if not users:
        print("No users found.")
        return

    for user in users:
        print(
            f"ID: {user.id} | Name: {user.name} | Role: {user.role}"
        )


def list_projects(manager, args):
    projects = manager.list_projects()

    if not projects:
        print("No projects found.")
        return

    for project in projects:
        print(
            f"ID: {project.id} | Title: {project.title} "
            f"| Owner ID: {project.user_id}"
        )


def list_tasks(manager, args):
    tasks = manager.list_tasks()

    if not tasks:
        print("No tasks found.")
        return

    for task in tasks:
        print(
            f"ID: {task.id} | Title: {task.title} "
            f"| Project ID: {task.project_id} | Status: {task.status}"
        )


def view_user(manager, args):
    user = manager.get_user(args.id)

    if not user:
        raise ValueError("User not found.")

    print(f"ID: {user.id}")
    print(f"Name: {user.name}")
    print(f"Role: {user.role}")
    print(f"Project IDs: {', '.join(user.project_ids)}")


def view_project(manager, args):
    project = manager.get_project(args.id)

    if not project:
        raise ValueError("Project not found.")

    print(f"ID: {project.id}")
    print(f"Title: {project.title}")
    print(f"Owner ID: {project.user_id}")
    print(f"Description: {project.description}")
    print(f"Task IDs: {', '.join(project.task_ids)}")


def view_task(manager, args):
    task = manager.get_task(args.id)

    if not task:
        raise ValueError("Task not found.")

    print(f"ID: {task.id}")
    print(f"Title: {task.title}")
    print(f"Project ID: {task.project_id}")
    print(f"Status: {task.status}")


def update_user(manager, args):
    user = manager.update_user(
        args.id,
        name=args.name,
        role=args.role
    )
    print(f"User updated: {user.name}")


def update_project(manager, args):
    project = manager.update_project(
        args.id,
        title=args.title,
        description=args.description
    )
    print(f"Project updated: {project.title}")


def update_task(manager, args):
    task = manager.update_task(
        args.id,
        title=args.title,
        status=args.status
    )
    print(f"Task updated: {task.title} (Status: {task.status})")


def build_parser():
    parser = argparse.ArgumentParser(
        description="CLI Project Management System"
    )

    parser.add_argument(
        "--data-dir",
        default="data",
        help="Directory used to store application data"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Add user
    add_user_parser = subparsers.add_parser(
        "add-user",
        help="Create a user"
    )
    add_user_parser.add_argument(
        "--name",
        required=True,
        help="User's name"
    )
    add_user_parser.add_argument(
        "--role",
        choices=["user", "admin"],
        default="user",
        help="User role (default: user)"
    )
    add_user_parser.set_defaults(func=add_user)

    # Add project
    add_project_parser = subparsers.add_parser(
        "add-project",
        help="Create a project"
    )
    add_project_parser.add_argument(
        "--user",
        required=True,
        help="Name of the project owner"
    )
    add_project_parser.add_argument(
        "--title",
        required=True,
        help="Project title"
    )
    add_project_parser.add_argument(
        "--description",
        default="",
        help="Project description"
    )
    add_project_parser.set_defaults(func=add_project)

    # Add task
    add_task_parser = subparsers.add_parser(
        "add-task",
        help="Create a task"
    )
    add_task_parser.add_argument(
        "--project",
        required=True,
        help="Project title"
    )
    add_task_parser.add_argument(
        "--title",
        required=True,
        help="Task title"
    )
    add_task_parser.set_defaults(func=add_task)

    # List commands
    for command, handler, help_text in [
        ("list-users", list_users, "List all users"),
        ("list-projects", list_projects, "List all projects"),
        ("list-tasks", list_tasks, "List all tasks"),
    ]:
        command_parser = subparsers.add_parser(
            command,
            help=help_text
        )
        command_parser.set_defaults(func=handler)

    # View commands
    for command, handler, help_text in [
        ("view-user", view_user, "View a user"),
        ("view-project", view_project, "View a project"),
        ("view-task", view_task, "View a task"),
    ]:
        command_parser = subparsers.add_parser(
            command,
            help=help_text
        )
        command_parser.add_argument(
            "--id",
            required=True,
            help="Record ID"
        )
        command_parser.set_defaults(func=handler)

    # Update user
    update_user_parser = subparsers.add_parser(
        "update-user",
        help="Update a user"
    )
    update_user_parser.add_argument("--id", required=True)
    update_user_parser.add_argument("--name")
    update_user_parser.add_argument(
        "--role",
        choices=["user", "admin"]
    )
    update_user_parser.set_defaults(func=update_user)

    # Update project
    update_project_parser = subparsers.add_parser(
        "update-project",
        help="Update a project"
    )
    update_project_parser.add_argument("--id", required=True)
    update_project_parser.add_argument("--title")
    update_project_parser.add_argument("--description")
    update_project_parser.set_defaults(func=update_project)

    # Update task
    update_task_parser = subparsers.add_parser(
        "update-task",
        help="Update a task"
    )
    update_task_parser.add_argument("--id", required=True)
    update_task_parser.add_argument("--title")
    update_task_parser.add_argument(
        "--status",
        choices=["pending", "in_progress", "completed"]
    )
    update_task_parser.set_defaults(func=update_task)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        manager = Manager(data_dir=args.data_dir)
        args.func(manager, args)

    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
