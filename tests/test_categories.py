def _create(client, name, sort_order=None):
    """辅助函数：创建分类，返回响应，留空sort_order用于默认排序"""
    payload = {'name': name}
    if sort_order is not None:
        payload['sort_order'] = sort_order
    return client.post('api/v1/categories', json=payload)


def test_create_and_get_category(client):
    r = _create(client, '小吃')
    assert r.status_code == 201
    created = r.json()['data']
    assert created['name'] == '小吃'
    assert created['is_visible'] is True

    r2 = client.get(f'/api/v1/categories/{created["id"]}')
    assert r2.status_code == 200
    assert r2.json()['data']['name'] == '小吃'


def test_list_sorted_by_sort_order(client):
    _create(client, '第三', sort_order=3)
    _create(client, '第一', sort_order=1)
    _create(client, '第二', sort_order=2)

    names = [c['name'] for c in client.get('api/v1/categories').json()['data']]
    assert names == ['第一', '第二', '第三']


def test_update_category_partial(client):
    category_id = _create(client, '旧名字').json()['data']['id']
    r = client.patch(f'api/v1/categories/{category_id}', json={'name': '新名字'})
    assert r.status_code == 200
    data = r.json()['data']
    assert data['name'] == '新名字'
    assert data['is_visible'] is True # 没传的字段保持不变


def test_duplicate_name_conflict(client):
    _create(client, '同名')
    r = _create(client, '同名')
    assert r.status_code == 409
    assert r.json()['code'] == 'conflict'


def test_update_to_own_name_not_conflict(client):
    """
    像名字这样的唯一值，我改我自己，但是传的是和旧值一样的值
    不应该判为重名
    """
    category_id = _create(client, '保留原名').json()['data']['id']
    r = client.patch(f'api/v1/categories/{category_id}', json={'name': '保留原名'})
    assert r.status_code == 200


def test_not_found_envelope(client):
    r = client.get('api/v1/categories/9999')
    assert r.status_code == 404
    body = r.json()
    assert body['success'] is False
    assert body['code'] == 'not_found'


def test_validation_error_envelope(client):
    r = _create(client, '一') # min_length=2
    assert r.status_code == 422
    assert r.json()['code'] == 'validation_error'


def test_set_visibility(client):
    category_id = _create(client, '可切换').json()['data']['id']
    url = f'api/v1/categories/{category_id}/visibility'

    r = client.patch(url, params={'visible': False})
    assert r.status_code == 200
    assert r.json()['data']['is_visible'] is False

    r = client.patch(url, params={'visible': True})
    assert r.json()['data']['is_visible'] is True


def test_visibility_not_found(client):
    """
    启停一个不存在的id应返回404
    """
    url = f'api/v1/categories/9999/visibility'
    r = client.patch(url, params={'visible': False})
    assert r.status_code == 404
    assert r.json()['code'] == 'not_found'