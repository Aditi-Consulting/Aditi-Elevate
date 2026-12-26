
import torch
import torch.nn as nn


class EnergyRNN(nn.Module):

    def __init__(
        self,
        input_size=1,
        hidden_size=64,
        num_layers=1,
        output_size=1
    ):
        super().__init__()

        self.rnn = nn.RNN(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True
        )

        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):

        # Process input sequence
        output, hidden = self.rnn(x)

        # Get the final time-step output
        last_output = output[:, -1, :]

        # Predict next energy consumption
        prediction = self.fc(last_output)

        return prediction
