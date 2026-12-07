"""
Copyright start
MIT License
Copyright (c) 2026 Fortinet Inc
Copyright end
"""

import requests
import json
from .constants import REQUEST_TIMEOUT, LOGGER_NAME, AUTH_API_ENDPOINT, error_msgs
from connectors.core.connector import get_logger, ConnectorError

logger = get_logger(LOGGER_NAME)


def get_auth_token(config, **kwargs):
    try:
        url = config.get("uRL") + AUTH_API_ENDPOINT
        verify_ssl = config.get("verify_ssl")
        credentials = {
            "user_id": f"{config.get('userID')}",
            "api_key": f"{config.get('integrationKey')}"
        }
        response = requests.post(url=url, json=credentials, timeout=REQUEST_TIMEOUT,verify=verify_ssl)
        if not response.ok:
            logger.error("Error: {0}".format(response.content))
            raise ConnectorError('Error: {0}'.format(response.content))
        access_token = response.json()["content"]["access_token"]
        if not access_token:
            logger.error("Error: {0}".format(response.json().get("message")))
            raise Exception('Error: {0}'.format(response.json().get("message")))
        return access_token
    except Exception as e:
        logger.error('{0}'.format(e))
        raise ConnectorError('{0}'.format(e))


def api_query_call(config, query=None, endpoint=None, **kwargs):
        try:
            url = config.get("uRL") + endpoint
            verify_ssl = config.get("verify_ssl")
            access_token = get_auth_token(config)
            header = {'Authorization': 'Bearer ' + access_token}
            response = requests.get(url=url, params=query, headers=header, timeout=REQUEST_TIMEOUT,verify=verify_ssl)
            if response.ok or response.status_code == 204:
                logger.info('Successfully got response for url {0}'.format(url))
                return response.json()
            else:
                if error_msgs.get(response.status_code):
                    logger.error("{0}".format(error_msgs.get(response.status_code, '')))
                    raise ConnectorError("{0}".format(error_msgs.get(response.status_code, '')))
                else:
                    response = json.loads(response.text)
                    logger.error(response)
                    raise ConnectorError(response)
        except requests.exceptions.SSLError:
                raise ConnectorError('SSL certificate validation failed')
        except requests.exceptions.ConnectTimeout:
                raise ConnectorError('The request timed out while trying to connect to the server')
        except requests.exceptions.ReadTimeout:
                raise ConnectorError(
                    'The server did not send any data in the allotted amount of time')
        except Exception as err:
                raise ConnectorError(str(err))

