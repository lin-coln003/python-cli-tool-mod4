
import argparse
import logging
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from manager import Manager
from services.authorization import AuthorizationError, AuthorizationService


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

console = Console()
error_console = Console(stderr=True)


# Output helpers

def success(message):
    console.print(Text(message, style="bold green"))


def error(message):
    error_console.print(Text(message, style="bold red"))



def create_table(title, columns):
    table = Table(
        title=title,
        header_style="bold cyan",
        border_style="blue",
        show_lines=True,
        expand=True
    )

    for column in columns:
        if column == "ID" or column.endswith("ID"):
            table.add_column(
                column,
                overflow="ellipsis",
                no_wrap=True,
                max_width=12
            )
        else:
            table.add_column(
                column,
                overflow="fold"
            )

    return table



def display_details(title, details):
    table = create_table(title, ["Property", "Value"])

    for key, value in details:
        table.add_row(Text(str(key)), Text(str(value)))

    console.print(Panel.fit(table, border_style="blue"))


def get_actor(manager, args):
    actor = manager.get_user(args.actor_id)

    if actor is None:
        raise AuthorizationError("Invalid actor ID.")

    return actor


def add_actor_argument(parser):
    parser.add_argument(
        "--actor-id",
        required=True,
        help="ID of the user performing this operation"
    )


# Bootstrap command

def bootstrap_admin(manager, args):
    admin = manager.bootstrap_admin(args.name)

    success(
        f"Administrator created: {admin.name} "
        f"(ID: {admin.id})"
    )


# Add commands

def add_user(manager, args):
    user = manager.add_user(
        args.name,
        args.role,
        actor_id=args.actor_id
    )

    success(
        f"User created: {user.name} "
        f"(ID: {user.id}, Role: {user.role})"
    )


def add_project(manager, args):
    project = manager.add_project(
        args.user,
        args.title,
        args.description,
        actor_id=args.actor_id
    )

    success(
        f"Project created: {project.title} "
        f"(ID: {project.id}, Owner ID: {project.user_id})"
    )


def add_task(manager, args):
    task = manager.add_task(
        args.project,
        args.title,
        actor_id=args.actor_id
    )

    success(
        f"Task created: {task.title} "
        f"(ID: {task.id}, Status: {task.status})"
    )


# List commands

def list_users(manager, args):
    users = manager.list_users(actor_id=args.actor_id)

    if not users:
        console.print("No users found.", style="yellow")
        return

    table = create_table("Users", ["ID", "Name", "Role"])

    for user in users:
        table.add_row(str(user.id), user.name, user.role)

    console.print(table)


def list_projects(manager, args):
    projects = manager.list_projects(actor_id=args.actor_id)

    if not projects:
        console.print("No projects found.", style="yellow")
        return

    table = create_table(
        "Projects",
        ["ID", "Title", "Owner ID"]
    )

    for project in projects:
        table.add_row(
            str(project.id),
            project.title,
            str(project.user_id)
        )

    console.print(table)


def list_tasks(manager, args):
    tasks = manager.list_tasks(actor_id=args.actor_id)

    if not tasks:
        console.print("No tasks found.", style="yellow")
        return

    table = create_table(
        "Tasks",
        ["ID", "Title", "Project ID", "Status"]
    )

    for task in tasks:
        table.add_row(
            str(task.id),
            task.title,
            str(task.project_id),
            task.status
        )

    console.print(table)


# View commands

def view_user(manager, args):
    user = manager.get_user(args.id)

    if user is None:
        raise ValueError("User not found.")

    actor = get_actor(manager, args)

    if not actor.is_admin() and actor.id != user.id:
        raise AuthorizationError(
            "Permission denied. You cannot view another user's details."
        )

    display_details(
        "User Details",
        [
            ("ID", user.id),
            ("Name", user.name),
            ("Role", user.role),
            ("Project IDs", ", ".join(user.project_ids) or "None")
        ]
    )


def view_project(manager, args):
    project = manager.get_project(args.id)

    if project is None:
        raise ValueError("Project not found.")

    actor = get_actor(manager, args)

    AuthorizationService.require_owner_or_admin(actor, project)

    display_details(
        "Project Details",
        [
            ("ID", project.id),
            ("Title", project.title),
            ("Owner ID", project.user_id),
            ("Description", project.description or "None"),
            ("Task IDs", ", ".join(project.task_ids) or "None")
        ]
    )


def view_task(manager, args):
    task = manager.get_task(args.id)

    if task is None:
        raise ValueError("Task not found.")

    project = manager.get_project(task.project_id)

    if project is None:
        raise ValueError("The task's project could not be found.")

    actor = get_actor(manager, args)

    AuthorizationService.require_owner_or_admin(actor, project)

    display_details(
        "Task Details",
        [
            ("ID", task.id),
            ("Title", task.title),
            ("Project ID", task.project_id),
            ("Status", task.status)
        ]
    )


# Update commands

def update_user(manager, args):
    user = manager.update_user(
        args.id,
        name=args.name,
        role=args.role,
        actor_id=args.actor_id
    )

    success(f"User updated: {user.name}")


def update_project(manager, args):
    project = manager.update_project(
        args.id,
        title=args.title,
        description=args.description,
        actor_id=args.actor_id
    )

    success(f"Project updated: {project.title}")


def update_task(manager, args):
    task = manager.update_task(
        args.id,
        title=args.title,
        status=args.status,
        actor_id=args.actor_id
    )

    success(
        f"Task updated: {task.title} "
        f"(Status: {task.status})"
    )


# Argument parser

def build_parser():
    parser = argparse.ArgumentParser(
        description="CLI Project Management System",
        epilog=(
            "First run: python main.py bootstrap-admin --name 'Admin'\n"
            "Then use --actor-id with protected commands.\n"
            "Use '<command> --help' for command-specific help."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter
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

    # Bootstrap administrator

    bootstrap_parser = subparsers.add_parser(
        "bootstrap-admin",
        help="Create the first administrator"
    )
    bootstrap_parser.add_argument(
        "--name",
        required=True,
        help="Administrator's name"
    )
    bootstrap_parser.set_defaults(func=bootstrap_admin)

    # Add user

    add_user_parser = subparsers.add_parser(
        "add-user",
        help="Create a user"
    )
    add_user_parser.add_argument("--name", required=True)
    add_user_parser.add_argument(
        "--role",
        choices=["user", "admin"],
        default="user"
    )
    add_actor_argument(add_user_parser)
    add_user_parser.set_defaults(func=add_user)

    # Add project

    add_project_parser = subparsers.add_parser(
        "add-project",
        help="Create a project"
    )
    add_project_parser.add_argument("--user", required=True)
    add_project_parser.add_argument("--title", required=True)
    add_project_parser.add_argument("--description", default="")
    add_actor_argument(add_project_parser)
    add_project_parser.set_defaults(func=add_project)

    # Add task

    add_task_parser = subparsers.add_parser(
        "add-task",
        help="Create a task"
    )
    add_task_parser.add_argument("--project", required=True)
    add_task_parser.add_argument("--title", required=True)
    add_actor_argument(add_task_parser)
    add_task_parser.set_defaults(func=add_task)

    # List commands

    for command, handler, help_text in [
        ("list-users", list_users, "List users"),
        ("list-projects", list_projects, "List accessible projects"),
        ("list-tasks", list_tasks, "List accessible tasks"),
    ]:
        command_parser = subparsers.add_parser(
            command,
            help=help_text
        )
        add_actor_argument(command_parser)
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
        command_parser.add_argument("--id", required=True)
        add_actor_argument(command_parser)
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
    add_actor_argument(update_user_parser)
    update_user_parser.set_defaults(func=update_user)

    # Update project

    update_project_parser = subparsers.add_parser(
        "update-project",
        help="Update a project"
    )
    update_project_parser.add_argument("--id", required=True)
    update_project_parser.add_argument("--title")
    update_project_parser.add_argument("--description")
    add_actor_argument(update_project_parser)
    update_project_parser.set_defaults(func=update_project)

    # Update task

    update_task_parser = subparsers.add_parser(
        "update-task",
        help="Update a task"
    )
    update_task_parser.add_argument("--id", required=True)
    update_task_parser.add_argument(
        "--title"
    )
    update_task_parser.add_argument(
        "--status",
        choices=["pending", "in_progress", "completed"]
    )
    add_actor_argument(update_task_parser)
    update_task_parser.set_defaults(func=update_task)

    return parser


# Application entry point

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        manager = Manager(data_dir=args.data_dir)
        args.func(manager, args)

    except (ValueError, OSError, AuthorizationError) as exception:
        error(f"Error: {exception}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
