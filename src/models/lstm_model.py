"""
LSTM/GRU Models for Forex Prediction
Using PyTorch for deep learning time series
"""
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from typing import Tuple, Optional
from sklearn.preprocessing import StandardScaler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LSTMForexModel(nn.Module):
    """
    LSTM model for forex price prediction
    """
    
    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 2,
        dropout: float = 0.2,
        bidirectional: bool = False
    ):
        """
        Initialize LSTM model
        
        Args:
            input_size: Number of input features
            hidden_size: Number of LSTM units
            num_layers: Number of LSTM layers
            dropout: Dropout rate
            bidirectional: Use bidirectional LSTM
        """
        super(LSTMForexModel, self).__init__()
        
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.bidirectional = bidirectional
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=bidirectional,
            batch_first=True
        )
        
        # Fully connected layers
        fc_input_size = hidden_size * 2 if bidirectional else hidden_size
        
        self.fc1 = nn.Linear(fc_input_size, 64)
        self.dropout1 = nn.Dropout(dropout)
        self.relu = nn.ReLU()
        
        self.fc2 = nn.Linear(64, 32)
        self.dropout2 = nn.Dropout(dropout)
        
        # Output: Regression (pips movement)
        self.fc_out = nn.Linear(32, 1)
        
    def forward(self, x):
        """
        Forward pass
        
        Args:
            x: Input tensor of shape (batch, sequence_length, input_size)
            
        Returns:
            Output tensor of shape (batch, 1)
        """
        # LSTM
        lstm_out, _ = self.lstm(x)
        
        # Take the last output
        lstm_out = lstm_out[:, -1, :]
        
        # Fully connected layers
        out = self.fc1(lstm_out)
        out = self.relu(out)
        out = self.dropout1(out)
        
        out = self.fc2(out)
        out = self.relu(out)
        out = self.dropout2(out)
        
        out = self.fc_out(out)
        
        return out


class GRUForexModel(nn.Module):
    """
    GRU model for forex price prediction (faster than LSTM)
    """
    
    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 2,
        dropout: float = 0.2,
        bidirectional: bool = False
    ):
        """
        Initialize GRU model
        
        Args:
            input_size: Number of input features
            hidden_size: Number of GRU units
            num_layers: Number of GRU layers
            dropout: Dropout rate
            bidirectional: Use bidirectional GRU
        """
        super(GRUForexModel, self).__init__()
        
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.bidirectional = bidirectional
        
        # GRU layers
        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=bidirectional,
            batch_first=True
        )
        
        # Fully connected layers
        fc_input_size = hidden_size * 2 if bidirectional else hidden_size
        
        self.fc1 = nn.Linear(fc_input_size, 64)
        self.dropout1 = nn.Dropout(dropout)
        self.relu = nn.ReLU()
        
        self.fc2 = nn.Linear(64, 32)
        self.dropout2 = nn.Dropout(dropout)
        
        # Output: Regression (pips movement)
        self.fc_out = nn.Linear(32, 1)
        
    def forward(self, x):
        """Forward pass"""
        gru_out, _ = self.gru(x)
        gru_out = gru_out[:, -1, :]
        
        out = self.fc1(gru_out)
        out = self.relu(out)
        out = self.dropout1(out)
        
        out = self.fc2(out)
        out = self.relu(out)
        out = self.dropout2(out)
        
        out = self.fc_out(out)
        
        return out


class ForexLSTMTrainer:
    """
    Trainer for LSTM/GRU forex models
    """
    
    def __init__(
        self,
        model_type: str = 'lstm',  # 'lstm' or 'gru'
        sequence_length: int = 24,  # Look back 24 hours
        hidden_size: int = 128,
        num_layers: int = 2,
        dropout: float = 0.2,
        learning_rate: float = 0.001,
        batch_size: int = 32,
        epochs: int = 100,
        early_stopping_patience: int = 10,
        device: str = None
    ):
        """
        Initialize trainer
        
        Args:
            model_type: 'lstm' or 'gru'
            sequence_length: Number of time steps to look back
            hidden_size: LSTM/GRU hidden units
            num_layers: Number of layers
            dropout: Dropout rate
            learning_rate: Learning rate
            batch_size: Batch size
            epochs: Max epochs
            early_stopping_patience: Patience for early stopping
            device: 'cpu' or 'cuda'
        """
        self.model_type = model_type
        self.sequence_length = sequence_length
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.dropout = dropout
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.epochs = epochs
        self.early_stopping_patience = early_stopping_patience
        
        # Device
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        logger.info(f"Using device: {self.device}")
        
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = None
    
    def create_sequences(
        self,
        X: np.ndarray,
        y: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for time series
        
        Args:
            X: Features (n_samples, n_features)
            y: Target (n_samples,)
            
        Returns:
            X_seq: (n_samples, sequence_length, n_features)
            y_seq: (n_samples,)
        """
        X_seq, y_seq = [], []
        
        for i in range(len(X) - self.sequence_length):
            X_seq.append(X[i:i + self.sequence_length])
            y_seq.append(y[i + self.sequence_length])
        
        return np.array(X_seq), np.array(y_seq)
    
    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None
    ) -> dict:
        """
        Train the model
        
        Args:
            X_train: Training features
            y_train: Training target (pips)
            X_val: Validation features (optional)
            y_val: Validation target (optional)
            
        Returns:
            Training history
        """
        logger.info(f"Training {self.model_type.upper()} model...")
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        if X_val is not None:
            X_val_scaled = self.scaler.transform(X_val)
        
        # Create sequences
        X_train_seq, y_train_seq = self.create_sequences(X_train_scaled, y_train)
        
        if X_val is not None:
            X_val_seq, y_val_seq = self.create_sequences(X_val_scaled, y_val)
        
        logger.info(f"Training sequences: {X_train_seq.shape}")
        
        # Convert to tensors
        X_train_tensor = torch.FloatTensor(X_train_seq).to(self.device)
        y_train_tensor = torch.FloatTensor(y_train_seq).unsqueeze(1).to(self.device)
        
        if X_val is not None:
            X_val_tensor = torch.FloatTensor(X_val_seq).to(self.device)
            y_val_tensor = torch.FloatTensor(y_val_seq).unsqueeze(1).to(self.device)
        
        # Create model
        input_size = X_train_seq.shape[2]
        
        if self.model_type == 'lstm':
            self.model = LSTMForexModel(
                input_size=input_size,
                hidden_size=self.hidden_size,
                num_layers=self.num_layers,
                dropout=self.dropout
            ).to(self.device)
        else:
            self.model = GRUForexModel(
                input_size=input_size,
                hidden_size=self.hidden_size,
                num_layers=self.num_layers,
                dropout=self.dropout
            ).to(self.device)
        
        # Loss and optimizer
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.learning_rate)
        
        # Training loop
        history = {
            'train_loss': [],
            'val_loss': []
        }
        
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(self.epochs):
            # Training
            self.model.train()
            
            # Mini-batch training
            total_loss = 0
            n_batches = len(X_train_tensor) // self.batch_size
            
            for i in range(n_batches):
                start_idx = i * self.batch_size
                end_idx = start_idx + self.batch_size
                
                X_batch = X_train_tensor[start_idx:end_idx]
                y_batch = y_train_tensor[start_idx:end_idx]
                
                # Forward pass
                outputs = self.model(X_batch)
                loss = criterion(outputs, y_batch)
                
                # Backward pass
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
            
            avg_train_loss = total_loss / n_batches
            history['train_loss'].append(avg_train_loss)
            
            # Validation
            if X_val is not None:
                self.model.eval()
                with torch.no_grad():
                    val_outputs = self.model(X_val_tensor)
                    val_loss = criterion(val_outputs, y_val_tensor).item()
                    history['val_loss'].append(val_loss)
                
                # Early stopping
                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    patience_counter = 0
                    # Save best model
                    torch.save(self.model.state_dict(), 'best_model.pth')
                else:
                    patience_counter += 1
                
                if patience_counter >= self.early_stopping_patience:
                    logger.info(f"Early stopping at epoch {epoch + 1}")
                    break
                
                if (epoch + 1) % 10 == 0:
                    logger.info(f"Epoch {epoch + 1}/{self.epochs} - "
                              f"Train Loss: {avg_train_loss:.6f} - "
                              f"Val Loss: {val_loss:.6f}")
            else:
                if (epoch + 1) % 10 == 0:
                    logger.info(f"Epoch {epoch + 1}/{self.epochs} - "
                              f"Train Loss: {avg_train_loss:.6f}")
        
        # Load best model
        if X_val is not None:
            self.model.load_state_dict(torch.load('best_model.pth'))
        
        logger.info("Training completed!")
        
        return history
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions
        
        Args:
            X: Features
            
        Returns:
            Predicted pips
        """
        self.model.eval()
        
        # Scale
        X_scaled = self.scaler.transform(X)
        
        # Create sequences
        X_seq = []
        for i in range(len(X_scaled) - self.sequence_length):
            X_seq.append(X_scaled[i:i + self.sequence_length])
        
        X_seq = np.array(X_seq)
        X_tensor = torch.FloatTensor(X_seq).to(self.device)
        
        # Predict
        with torch.no_grad():
            predictions = self.model(X_tensor)
        
        return predictions.cpu().numpy().flatten()


if __name__ == '__main__':
    logger.info("LSTM/GRU Model module loaded successfully!")
    logger.info(f"PyTorch version: {torch.__version__}")
    logger.info(f"CUDA available: {torch.cuda.is_available()}")

