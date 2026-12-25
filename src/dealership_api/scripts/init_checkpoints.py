from langgraph.checkpoint.postgres import PostgresSaver

from dealership_api.database import get_checkpoint_dsn


def main() -> None:
    with PostgresSaver.from_conn_string(
        get_checkpoint_dsn()
    ) as checkpointer:
        checkpointer.setup()

    print("Checkpoint tables initialized successfully")


if __name__ == "__main__":
    main()