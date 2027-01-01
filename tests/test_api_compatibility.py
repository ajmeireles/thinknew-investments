from investment_ledger.api_compatibility import findings


def test_removed_operation():
    assert findings({"paths": {"/health": {"get": {}}}}, {"paths": {}})


def test_added_operation():
    assert not findings({"paths": {}}, {"paths": {"/health": {"get": {}}}})


def test_changed_response():
    old = {"paths": {"/a": {"get": {"responses": {"200": {}}}}}}
    new = {"paths": {"/a": {"get": {"responses": {"403": {}}}}}}
    assert findings(old, new)


def test_changed_component():
    old = {"components": {"schemas": {"A": {"type": "string"}}}}
    new = {"components": {"schemas": {"A": {"type": "integer"}}}}
    assert findings(old, new)


def test_description_only():
    old = {"paths": {"/a": {"get": {"description": "old"}}}}
    new = {"paths": {"/a": {"get": {"description": "new"}}}}
    assert not findings(old, new)


def test_security_change():
    assert findings({}, {"security": [{"bearer": []}]})
