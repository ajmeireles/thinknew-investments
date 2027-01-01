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


def test_changed_shared_path_parameters():
    old = {"paths": {"/items/{id}": {
        "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "string"}}],
        "get": {"responses": {"200": {}}},
    }}}
    new = {"paths": {"/items/{id}": {
        "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
        "get": {"responses": {"200": {}}},
    }}}
    assert any("path-level parameters" in issue for issue in findings(old, new))


def test_removed_shared_path_parameters():
    old = {"paths": {"/items/{id}": {"parameters": [{"name": "id", "in": "path"}], "get": {}}}}
    new = {"paths": {"/items/{id}": {"get": {}}}}
    assert findings(old, new)


def test_added_shared_path_parameters_requires_review():
    old = {"paths": {"/items": {"get": {}}}}
    new = {"paths": {"/items": {"parameters": [{"name": "trace", "in": "header"}], "get": {}}}}
    assert findings(old, new)


def test_operation_security_change():
    old = {"paths": {"/session": {"get": {"security": [{"Bearer": []}]}}}}
    new = {"paths": {"/session": {"get": {"security": []}}}}
    assert findings(old, new)


def test_referenced_schema_change():
    old = {"paths": {"/items": {"get": {"responses": {"200": {"content": {
        "application/json": {"schema": {"$ref": "#/components/schemas/Item"}}
    }}}}}}, "components": {"schemas": {"Item": {"type": "object", "required": ["id"]}}}}
    new = {"paths": old["paths"], "components": {"schemas": {"Item": {
        "type": "object", "required": ["id"], "properties": {"id": {"type": "integer"}}
    }}}}
    assert findings(old, new)


def test_removed_required_property():
    old = {"components": {"schemas": {"Item": {
        "type": "object", "required": ["id"], "properties": {"id": {"type": "string"}}
    }}}}
    new = {"components": {"schemas": {"Item": {
        "type": "object", "properties": {"id": {"type": "string"}}
    }}}}
    assert findings(old, new)


def test_additive_schema_field_still_requires_review():
    old = {"components": {"schemas": {"Item": {"type": "object", "properties": {
        "id": {"type": "string"}
    }}}}}
    new = {"components": {"schemas": {"Item": {"type": "object", "properties": {
        "id": {"type": "string"}, "optional": {"type": "string"}
    }}}}}
    assert any("Changed or removed component" in issue for issue in findings(old, new))


def test_additive_schema_is_permitted():
    assert not findings({"components": {"schemas": {}}}, {
        "components": {"schemas": {"New": {"type": "string"}}}
    })
