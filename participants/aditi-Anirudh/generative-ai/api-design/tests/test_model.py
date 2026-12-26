
import torch

from model import EnergyRNN


def test_model_output_shape():

    model = EnergyRNN()

    x = torch.randn(32, 60, 1)

    prediction = model(x)

    assert prediction.shape == (32, 1)


def test_model_single_prediction():

    model = EnergyRNN()

    x = torch.randn(1, 60, 1)

    prediction = model(x)

    assert prediction.shape == (1, 1)


def test_model_parameters():

    model = EnergyRNN()

    assert model.rnn.input_size == 1
    assert model.rnn.hidden_size == 64
    assert model.rnn.num_layers == 1


def test_model_output_is_tensor():

    model = EnergyRNN()

    x = torch.randn(8, 60, 1)

    prediction = model(x)

    assert isinstance(prediction, torch.Tensor)
