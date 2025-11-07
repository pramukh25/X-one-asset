import asyncio
import aiomysql
from datetime import datetime
from typing import Dict, Any, Optional, List, Union
from contextlib import asynccontextmanager
import logging
from jinja2 import Environment, FileSystemLoader, select_autoescape
import os
from app.config import settings

mysql_pool: Optional[aiomysql.Pool] = None


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

if not logger.hasHandlers():
    handler = logging.StreamHandler()
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(levelname)s:%(name)s:%(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)


async def create_mysql_pool():
    global mysql_pool
    try:
        mysql_pool = await aiomysql.create_pool(
            host=settings.db_host,
            port=settings.db_port,
            user=settings.db_user,
            password=settings.db_password,
            db=settings.db_name,
            minsize=1,
            maxsize=settings.pool_size,
            charset='utf8mb4',
            autocommit=True
        )
        logger.info("MySQL connection pool created successfully")
        return mysql_pool
    except Exception as e:
        logger.error(f"Failed to create MySQL pool: {str(e)}")
        raise


async def get_mysql_pool():
    global mysql_pool
    if mysql_pool is None:
        await create_mysql_pool()
    return mysql_pool


@asynccontextmanager
async def get_db_connection():
    pool = await get_mysql_pool()
    connection = None
    try:
        connection = await pool.acquire()
        yield connection
    except Exception as e:
        logger.error(f"Database connection error: {str(e)}")
        raise
    finally:
        if connection:
            await pool.release(connection)



async def execute_stored_procedure(
    connection,
    procedure_name: str,
    parameters: Optional[Dict[str, Any]] = None,
    fetch_one: bool = False,
    fetch_all: bool = True
) -> Union[Dict[str, Any], List[Dict[str, Any]], None]:
    
    try:
        cursor = await connection.cursor(aiomysql.DictCursor)
        if parameters:
            param_values = [v if v not in (None, "") else None for v in parameters.values()]
            param_placeholders = ', '.join(['%s'] * len(param_values))
            query = f"CALL {procedure_name}({param_placeholders})"
            logger.info(f"Executing stored procedure: {procedure_name}")
            logger.info(f"Query: {query}")
            logger.info(f"Parameters: {param_values}")
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"Parsed Query (debug only, do not use in prod with sensitive data): {interpolate_query(query, param_values)}")
            await cursor.execute(query, param_values)
        else:
            query = f"CALL {procedure_name}()"
            logger.info(f"Executing stored procedure: {procedure_name}")
            logger.info(f"Query: {query}")
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"Parsed Query (debug only, do not use in prod with sensitive data): {query}")
            await cursor.execute(query)
        await cursor.nextset()
        if fetch_one:
            return await cursor.fetchone()
        elif fetch_all:
            return await cursor.fetchall()
        return None
    except Exception as e:
        logger.error(f"Error executing stored procedure {procedure_name}: {str(e)}")
        raise
    finally:
        await cursor.close()


def interpolate_query(query: str, params: list) -> str:
    result = query
    for val in params:
        if val is None:
            result = result.replace('%s', 'NULL', 1)
        elif isinstance(val, str):
            result = result.replace('%s', f"'{val}'", 1)
        else:
            result = result.replace('%s', str(val), 1)
    return result


def api_response(
    data: Any = None,
    message: str = "Success",
    success: bool = True,
    status_code: int = 200,
    error: Any = None
) -> dict:
    resp = {
        "success": success,
        "message": message,
        "status": status_code,
    }
    if success:
        resp["data"] = data
    else:
        resp["error"] = error or {"message": message}
    return resp


def snake_to_camel(snake_str: str) -> str:
    components = snake_str.split('_')
    return components[0] + ''.join(word.capitalize() for word in components[1:])


def camel_to_snake(camel_str: str) -> str:
    import re
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', camel_str)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


def convert_keys_to_camel(data: Union[Dict, List]) -> Union[Dict, List]:
    if isinstance(data, dict):
        return {snake_to_camel(key): convert_keys_to_camel(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [convert_keys_to_camel(item) for item in data]
    else:
        return data


def convert_keys_to_snake(data: Union[Dict, List]) -> Union[Dict, List]:
    if isinstance(data, dict):
        return {camel_to_snake(key): convert_keys_to_snake(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [convert_keys_to_snake(item) for item in data]
    else:
        return data


def validate_employee_code(employee_code: str) -> bool:
    if not employee_code:
        return False
    return len(employee_code.strip()) > 0


def sanitize_string(value: Any) -> Optional[str]:
    if value is None:
        return None
    return str(value).strip() if str(value).strip() else None


def render_template(template_name: str, context: Dict[str, Any]) -> str:
    template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
    env = Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=select_autoescape(['html', 'xml'])
    )
    template = env.get_template(template_name)
    return template.render(context)


def generate_request_id() -> str:
    import uuid
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    return f"BU-{timestamp}-{unique_id}"


def generate_tag_token(employee_code: str, serial_number: str) -> str:
    """
    Generate a unique token for tag approval/rejection.
    Format: TAG-{employee_code}-{serial_number}-{timestamp}-{uuid}
    """
    import uuid
    import hashlib
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    # Create a hash to make it more secure
    data = f"{employee_code}-{serial_number}-{timestamp}"
    hash_suffix = hashlib.md5(data.encode()).hexdigest()[:8]
    return f"TAG-{timestamp}-{unique_id}-{hash_suffix}"


async def close_mysql_pool():
    global mysql_pool
    if mysql_pool:
        mysql_pool.close()
        await mysql_pool.wait_closed()
        mysql_pool = None
        logger.info("MySQL connection pool closed")
