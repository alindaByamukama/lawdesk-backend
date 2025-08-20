def tag_auth_paths(result, generator, request, public):
    paths = result.get('paths', {})
    for path, item in paths.items():
        if path.startswith('/auth/'):
            for method, op in item.items():
                if isinstance(op, dict):
                    op['tags'] = ['Auth']
    return result