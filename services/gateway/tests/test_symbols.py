def test_list_symbols(client, integration_ready):
    response = client.get("/api/v1/symbols")
    assert response.status_code == 200
    symbols = response.json()
    assert isinstance(symbols, list)


def test_get_symbol_not_found(client, integration_ready):
    response = client.get("/api/v1/symbols/NOTREAL")
    assert response.status_code == 404
