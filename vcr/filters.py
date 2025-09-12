from six import BytesIO, text_type
from six.moves.urllib.parse import urlparse, urlencode, urlunparse
import copy
import json

from .compat import collections


def remove_headers(request, headers_to_remove):
    headers = copy.copy(request.headers)
    headers_to_remove = [h.lower() for h in headers_to_remove]
    keys = [k for k in headers if k.lower() in headers_to_remove]
    if keys:
        for k in keys:
            headers.pop(k)
        request.headers = headers
    return request


def remove_query_parameters(request, query_parameters_to_remove):
    """TODO: Implement this function"""
    parsed_url = urlparse(request.url)
    
    if parsed_url.query:
        # Parse existing query parameters
        query_params = []
        for param in parsed_url.query.split('&'):
            if '=' in param:
                key, value = param.split('=', 1)
            else:
                key, value = param, ''
            
            # Only keep parameters that are not in the removal list
            if key not in query_parameters_to_remove:
                query_params.append(param)
        
        # Reconstruct the query string
        new_query = '&'.join(query_params)
        
        # Rebuild the URL with the filtered query string
        new_parsed_url = parsed_url._replace(query=new_query)
        request.url = urlunparse(new_parsed_url)
    
    return request


def remove_post_data_parameters(request, post_data_parameters_to_remove):
    if request.method == 'POST' and not isinstance(request.body, BytesIO):
        if ('Content-Type' in request.headers and
                request.headers['Content-Type'] == 'application/json'):
            json_data = json.loads(request.body.decode('utf-8'))
            for k in list(json_data.keys()):
                if k in post_data_parameters_to_remove:
                    del json_data[k]
            request.body = json.dumps(json_data).encode('utf-8')
        else:
            post_data = collections.OrderedDict()
            if isinstance(request.body, text_type):
                request.body = request.body.encode('utf-8')

            for k, sep, v in (p.partition(b'=') for p in request.body.split(b'&')):
                if k in post_data:
                    post_data[k].append(v)
                elif len(k) > 0 and k.decode('utf-8') not in post_data_parameters_to_remove:
                    post_data[k] = [v]
            request.body = b'&'.join(
                b'='.join([k, v])
                for k, vals in post_data.items() for v in vals)
    return request
