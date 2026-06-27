import pytest
from unittest.mock import patch, MagicMock

@patch('app.services.model_service.tf.keras.models.load_model')
def test_model_service_predict(mock_load_model):
    # Mocking the predict method to return a dummy value
    mock_model = MagicMock()
    # Mock return value of model.predict to simulate [[score]]
    mock_model.predict.return_value = [[0.85]]
    mock_load_model.return_value = mock_model
    
    from app.services.model_service import ModelService
    
    # We must instantiate a new one to avoid singleton conflicts
    service = ModelService.__new__(ModelService)
    service.model = mock_model
    
    sentiment, score = service.predict("Good product")
    assert sentiment == "positive"
    assert score == 0.85
    mock_model.predict.assert_called_once()
