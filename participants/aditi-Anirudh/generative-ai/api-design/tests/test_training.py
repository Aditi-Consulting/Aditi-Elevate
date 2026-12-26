
import torch
import torch.nn as nn

from model import EnergyRNN
from training import (
    create_dataloader,
    train_one_epoch,
    evaluate_model,
    train_model
)


def get_sample_data():

    X = torch.randn(100, 60, 1)
    y = torch.randn(100, 1)

    return X, y


def test_create_dataloader():

    X, y = get_sample_data()

    loader = create_dataloader(
        X, y, batch_size=32
    )

    assert len(loader) == 4

    X_batch, y_batch = next(iter(loader))

    assert X_batch.shape == (32, 60, 1)
    assert y_batch.shape == (32, 1)


def test_train_one_epoch():

    X, y = get_sample_data()

    loader = create_dataloader(X, y, batch_size=32)

    model = EnergyRNN()

    criterion = nn.MSELoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.001
    )

    initial_weight = model.fc.weight.detach().clone()

    loss = train_one_epoch(
        model,
        loader,
        criterion,
        optimizer,
        "cpu"
    )

    assert isinstance(loss, float)
    assert loss >= 0

    assert not torch.equal(
        initial_weight,
        model.fc.weight.detach()
    )


def test_evaluate_model():

    X, y = get_sample_data()

    loader = create_dataloader(X, y)

    model = EnergyRNN()

    criterion = nn.MSELoss()

    loss = evaluate_model(
        model,
        loader,
        criterion,
        "cpu"
    )

    assert isinstance(loss, float)
    assert loss >= 0


def test_train_model():

    X, y = get_sample_data()

    train_loader = create_dataloader(X, y)
    val_loader = create_dataloader(X, y)

    model = EnergyRNN()

    trained_model, history = train_model(
        model,
        train_loader,
        val_loader,
        epochs=2,
        learning_rate=0.001
    )

    assert isinstance(trained_model, EnergyRNN)

    assert len(history["train_loss"]) == 2
    assert len(history["val_loss"]) == 2
