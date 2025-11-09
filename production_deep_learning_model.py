"""
PRODUCTION DEEP LEARNING MODEL
===============================
State-of-the-art neural network architecture for forex prediction

Architecture:
1. Multi-Head Attention (Transformer-style)
2. Bidirectional LSTM layers
3. GRU layers for faster training
4. Residual connections
5. Batch normalization
6. Dropout for regularization
7. Ensemble of multiple architectures

Models:
- LSTM Model (sequential patterns)
- GRU Model (faster, similar performance)
- Transformer Model (attention mechanism)
- CNN-LSTM Hybrid (local + sequential patterns)
- Ensemble (combines all models)

Author: StarTrade AI
Date: 2025-11-09
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pandas as pd
from typing import Tuple, Optional, Dict
from sklearn.preprocessing import StandardScaler
import logging
from tqdm import tqdm
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ==================== DATASET ====================

class ForexDataset(Dataset):
    """PyTorch Dataset for forex time series"""
    
    def __init__(self, X: np.ndarray, y: np.ndarray, sequence_length: int = 60):
        """
        Initialize dataset
        
        Args:
            X: Features (samples, features)
            y: Target (samples,)
            sequence_length: Number of timesteps to look back
        """
        self.X = torch.FloatTensor(X)
        self.y = torch.FloatTensor(y)
        self.sequence_length = sequence_length
    
    def __len__(self):
        return len(self.X) - self.sequence_length
    
    def __getitem__(self, idx):
        # Get sequence
        x_seq = self.X[idx:idx + self.sequence_length]
        y_val = self.y[idx + self.sequence_length]
        
        return x_seq, y_val


# ==================== ATTENTION MECHANISM ====================

class MultiHeadAttention(nn.Module):
    """Multi-head attention mechanism"""
    
    def __init__(self, d_model: int, num_heads: int = 8, dropout: float = 0.1):
        super().__init__()
        
        assert d_model % num_heads == 0
        
        self.d_model = d_model
        self.num_heads = num_heads
        self.d_k = d_model // num_heads
        
        self.W_q = nn.Linear(d_model, d_model)
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)
        self.W_o = nn.Linear(d_model, d_model)
        
        self.dropout = nn.Dropout(dropout)
        self.layer_norm = nn.LayerNorm(d_model)
    
    def forward(self, x):
        batch_size, seq_len, d_model = x.size()
        
        # Linear projections
        Q = self.W_q(x).view(batch_size, seq_len, self.num_heads, self.d_k).transpose(1, 2)
        K = self.W_k(x).view(batch_size, seq_len, self.num_heads, self.d_k).transpose(1, 2)
        V = self.W_v(x).view(batch_size, seq_len, self.num_heads, self.d_k).transpose(1, 2)
        
        # Scaled dot-product attention
        scores = torch.matmul(Q, K.transpose(-2, -1)) / np.sqrt(self.d_k)
        attention = torch.softmax(scores, dim=-1)
        attention = self.dropout(attention)
        
        # Apply attention to values
        context = torch.matmul(attention, V)
        context = context.transpose(1, 2).contiguous().view(batch_size, seq_len, d_model)
        
        # Output projection
        output = self.W_o(context)
        
        # Residual connection + layer norm
        output = self.layer_norm(x + self.dropout(output))
        
        return output


# ==================== TRANSFORMER MODEL ====================

class TransformerForexModel(nn.Module):
    """Transformer model for forex prediction"""
    
    def __init__(
        self,
        input_size: int,
        d_model: int = 128,
        num_heads: int = 8,
        num_layers: int = 3,
        dropout: float = 0.2
    ):
        super().__init__()
        
        self.input_projection = nn.Linear(input_size, d_model)
        
        # Positional encoding
        self.positional_encoding = nn.Parameter(torch.randn(1, 1000, d_model))
        
        # Transformer layers
        self.attention_layers = nn.ModuleList([
            MultiHeadAttention(d_model, num_heads, dropout)
            for _ in range(num_layers)
        ])
        
        # Feed-forward layers
        self.ff_layers = nn.ModuleList([
            nn.Sequential(
                nn.Linear(d_model, d_model * 4),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(d_model * 4, d_model),
                nn.Dropout(dropout),
                nn.LayerNorm(d_model)
            )
            for _ in range(num_layers)
        ])
        
        # Output layers
        self.fc1 = nn.Linear(d_model, 64)
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(64, 1)
    
    def forward(self, x):
        # Input projection
        x = self.input_projection(x)
        
        # Add positional encoding
        seq_len = x.size(1)
        x = x + self.positional_encoding[:, :seq_len, :]
        
        # Transformer layers
        for attention, ff in zip(self.attention_layers, self.ff_layers):
            # Attention
            x = attention(x)
            
            # Feed-forward with residual
            x = x + ff(x)
        
        # Take last timestep
        x = x[:, -1, :]
        
        # Output
        x = self.fc1(x)
        x = torch.relu(x)
        x = self.dropout(x)
        x = self.fc2(x)
        
        return x


# ==================== LSTM MODEL ====================

class AdvancedLSTMModel(nn.Module):
    """Advanced LSTM with residual connections"""
    
    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 3,
        dropout: float = 0.2,
        bidirectional: bool = True
    ):
        super().__init__()
        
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
        
        # Batch normalization
        lstm_output_size = hidden_size * 2 if bidirectional else hidden_size
        self.batch_norm = nn.BatchNorm1d(lstm_output_size)
        
        # Attention layer
        self.attention = nn.Sequential(
            nn.Linear(lstm_output_size, lstm_output_size),
            nn.Tanh(),
            nn.Linear(lstm_output_size, 1)
        )
        
        # Output layers
        self.fc1 = nn.Linear(lstm_output_size, 128)
        self.dropout1 = nn.Dropout(dropout)
        self.fc2 = nn.Linear(128, 64)
        self.dropout2 = nn.Dropout(dropout)
        self.fc3 = nn.Linear(64, 1)
    
    def forward(self, x):
        # LSTM
        lstm_out, _ = self.lstm(x)
        
        # Attention mechanism
        attention_weights = torch.softmax(self.attention(lstm_out), dim=1)
        context = torch.sum(attention_weights * lstm_out, dim=1)
        
        # Batch norm
        context = self.batch_norm(context)
        
        # Fully connected layers
        out = self.fc1(context)
        out = torch.relu(out)
        out = self.dropout1(out)
        
        out = self.fc2(out)
        out = torch.relu(out)
        out = self.dropout2(out)
        
        out = self.fc3(out)
        
        return out


# ==================== GRU MODEL ====================

class AdvancedGRUModel(nn.Module):
    """Advanced GRU model (faster than LSTM)"""
    
    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_layers: int = 3,
        dropout: float = 0.2,
        bidirectional: bool = True
    ):
        super().__init__()
        
        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            bidirectional=bidirectional,
            batch_first=True
        )
        
        gru_output_size = hidden_size * 2 if bidirectional else hidden_size
        
        self.batch_norm = nn.BatchNorm1d(gru_output_size)
        
        self.fc1 = nn.Linear(gru_output_size, 128)
        self.dropout1 = nn.Dropout(dropout)
        self.fc2 = nn.Linear(128, 64)
        self.dropout2 = nn.Dropout(dropout)
        self.fc3 = nn.Linear(64, 1)
    
    def forward(self, x):
        # GRU
        gru_out, _ = self.gru(x)
        
        # Take last output
        out = gru_out[:, -1, :]
        
        # Batch norm
        out = self.batch_norm(out)
        
        # Fully connected
        out = self.fc1(out)
        out = torch.relu(out)
        out = self.dropout1(out)
        
        out = self.fc2(out)
        out = torch.relu(out)
        out = self.dropout2(out)
        
        out = self.fc3(out)
        
        return out


# ==================== CNN-LSTM HYBRID ====================

class CNNLSTMModel(nn.Module):
    """CNN-LSTM hybrid for local + sequential patterns"""
    
    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        dropout: float = 0.2
    ):
        super().__init__()
        
        # CNN layers for local patterns
        self.conv1 = nn.Conv1d(in_channels=input_size, out_channels=64, kernel_size=3, padding=1)
        self.conv2 = nn.Conv1d(in_channels=64, out_channels=128, kernel_size=3, padding=1)
        self.pool = nn.MaxPool1d(kernel_size=2)
        self.dropout_conv = nn.Dropout(dropout)
        
        # LSTM for sequential patterns
        self.lstm = nn.LSTM(
            input_size=128,
            hidden_size=hidden_size,
            num_layers=2,
            dropout=dropout,
            bidirectional=True,
            batch_first=True
        )
        
        # Output layers
        lstm_output_size = hidden_size * 2
        self.fc1 = nn.Linear(lstm_output_size, 64)
        self.dropout1 = nn.Dropout(dropout)
        self.fc2 = nn.Linear(64, 1)
    
    def forward(self, x):
        # Transpose for CNN (batch, features, sequence)
        x = x.transpose(1, 2)
        
        # CNN layers
        x = self.conv1(x)
        x = torch.relu(x)
        x = self.dropout_conv(x)
        
        x = self.conv2(x)
        x = torch.relu(x)
        x = self.dropout_conv(x)
        
        # Transpose back for LSTM (batch, sequence, features)
        x = x.transpose(1, 2)
        
        # LSTM
        lstm_out, _ = self.lstm(x)
        
        # Take last output
        out = lstm_out[:, -1, :]
        
        # Fully connected
        out = self.fc1(out)
        out = torch.relu(out)
        out = self.dropout1(out)
        
        out = self.fc2(out)
        
        return out


# ==================== ENSEMBLE MODEL ====================

class EnsembleDeepLearningModel:
    """
    Ensemble of deep learning models
    Combines LSTM, GRU, Transformer, and CNN-LSTM
    """
    
    def __init__(
        self,
        input_size: int,
        sequence_length: int = 60,
        device: str = None
    ):
        """
        Initialize ensemble
        
        Args:
            input_size: Number of input features
            sequence_length: Sequence length for time series
            device: 'cuda' or 'cpu'
        """
        self.input_size = input_size
        self.sequence_length = sequence_length
        
        # Auto-detect device
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        logger.info(f"Using device: {self.device}")
        
        # Initialize models
        self.models = {
            'lstm': AdvancedLSTMModel(input_size).to(self.device),
            'gru': AdvancedGRUModel(input_size).to(self.device),
            'transformer': TransformerForexModel(input_size).to(self.device),
            'cnn_lstm': CNNLSTMModel(input_size).to(self.device)
        }
        
        self.scaler = StandardScaler()
        self.is_trained = False
        
        logger.info(f"Initialized {len(self.models)} models:")
        for name, model in self.models.items():
            num_params = sum(p.numel() for p in model.parameters())
            logger.info(f"  {name}: {num_params:,} parameters")
    
    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        epochs: int = 50,
        batch_size: int = 64,
        learning_rate: float = 0.001
    ) -> Dict:
        """
        Train all models in ensemble
        
        Args:
            X_train: Training features
            y_train: Training targets
            X_val: Validation features
            y_val: Validation targets
            epochs: Number of epochs
            batch_size: Batch size
            learning_rate: Learning rate
            
        Returns:
            Training metrics
        """
        logger.info("\n" + "="*80)
        logger.info("TRAINING ENSEMBLE DEEP LEARNING MODELS")
        logger.info("="*80)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        
        # Create datasets
        train_dataset = ForexDataset(X_train_scaled, y_train, self.sequence_length)
        val_dataset = ForexDataset(X_val_scaled, y_val, self.sequence_length)
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        
        # Train each model
        results = {}
        
        for model_name, model in self.models.items():
            logger.info(f"\n[{model_name.upper()}] Training...")
            
            # Optimizer and loss
            optimizer = optim.Adam(model.parameters(), lr=learning_rate)
            criterion = nn.MSELoss()
            scheduler = optim.lr_scheduler.ReduceLROnPlateau(
                optimizer, mode='min', factor=0.5, patience=5, verbose=True
            )
            
            best_val_loss = float('inf')
            patience_counter = 0
            max_patience = 10
            
            for epoch in range(epochs):
                # Training
                model.train()
                train_loss = 0
                
                for X_batch, y_batch in train_loader:
                    X_batch = X_batch.to(self.device)
                    y_batch = y_batch.to(self.device).unsqueeze(1)
                    
                    optimizer.zero_grad()
                    outputs = model(X_batch)
                    loss = criterion(outputs, y_batch)
                    loss.backward()
                    
                    # Gradient clipping
                    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                    
                    optimizer.step()
                    train_loss += loss.item()
                
                train_loss /= len(train_loader)
                
                # Validation
                model.eval()
                val_loss = 0
                
                with torch.no_grad():
                    for X_batch, y_batch in val_loader:
                        X_batch = X_batch.to(self.device)
                        y_batch = y_batch.to(self.device).unsqueeze(1)
                        
                        outputs = model(X_batch)
                        loss = criterion(outputs, y_batch)
                        val_loss += loss.item()
                
                val_loss /= len(val_loader)
                
                # Learning rate scheduling
                scheduler.step(val_loss)
                
                # Early stopping
                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    patience_counter = 0
                    # Save best model
                    torch.save(model.state_dict(), f'models/best_{model_name}.pth')
                else:
                    patience_counter += 1
                
                if patience_counter >= max_patience:
                    logger.info(f"  Early stopping at epoch {epoch+1}")
                    break
                
                # Log progress every 10 epochs
                if (epoch + 1) % 10 == 0:
                    logger.info(f"  Epoch {epoch+1}/{epochs} - Train Loss: {train_loss:.6f}, Val Loss: {val_loss:.6f}")
            
            # Load best model
            model.load_state_dict(torch.load(f'models/best_{model_name}.pth'))
            
            # Final evaluation
            model.eval()
            predictions = []
            actuals = []
            
            with torch.no_grad():
                for X_batch, y_batch in val_loader:
                    X_batch = X_batch.to(self.device)
                    outputs = model(X_batch)
                    predictions.extend(outputs.cpu().numpy())
                    actuals.extend(y_batch.numpy())
            
            predictions = np.array(predictions).flatten()
            actuals = np.array(actuals)
            
            # Calculate metrics
            mae = np.mean(np.abs(predictions - actuals))
            rmse = np.sqrt(np.mean((predictions - actuals) ** 2))
            directional_accuracy = np.mean((np.sign(predictions) == np.sign(actuals)).astype(int)) * 100
            
            results[model_name] = {
                'mae': mae,
                'rmse': rmse,
                'directional_accuracy': directional_accuracy,
                'best_val_loss': best_val_loss
            }
            
            logger.info(f"  ✅ {model_name.upper()} trained!")
            logger.info(f"     MAE: {mae:.4f} | RMSE: {rmse:.4f} | Dir Acc: {directional_accuracy:.1f}%")
        
        self.is_trained = True
        
        # Ensemble results
        logger.info("\n" + "="*80)
        logger.info("ENSEMBLE TRAINING COMPLETE")
        logger.info("="*80)
        
        for model_name, metrics in results.items():
            logger.info(f"{model_name.upper()}:")
            logger.info(f"  MAE: {metrics['mae']:.4f}")
            logger.info(f"  RMSE: {metrics['rmse']:.4f}")
            logger.info(f"  Directional Accuracy: {metrics['directional_accuracy']:.1f}%")
        
        avg_dir_acc = np.mean([m['directional_accuracy'] for m in results.values()])
        logger.info(f"\nAverage Directional Accuracy: {avg_dir_acc:.1f}%")
        logger.info("="*80)
        
        return results
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make ensemble predictions
        
        Args:
            X: Features
            
        Returns:
            Ensemble predictions
        """
        if not self.is_trained:
            raise ValueError("Models not trained yet!")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Create dataset
        dataset = ForexDataset(X_scaled, np.zeros(len(X)), self.sequence_length)
        dataloader = DataLoader(dataset, batch_size=64, shuffle=False)
        
        # Get predictions from each model
        all_predictions = []
        
        for model_name, model in self.models.items():
            model.eval()
            predictions = []
            
            with torch.no_grad():
                for X_batch, _ in dataloader:
                    X_batch = X_batch.to(self.device)
                    outputs = model(X_batch)
                    predictions.extend(outputs.cpu().numpy())
            
            all_predictions.append(np.array(predictions).flatten())
        
        # Ensemble: average predictions
        ensemble_predictions = np.mean(all_predictions, axis=0)
        
        return ensemble_predictions
    
    def save(self, path: str):
        """Save ensemble models"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        torch.save({
            'models': {name: model.state_dict() for name, model in self.models.items()},
            'scaler': self.scaler,
            'input_size': self.input_size,
            'sequence_length': self.sequence_length
        }, path)
        
        logger.info(f"Ensemble saved to {path}")
    
    def load(self, path: str):
        """Load ensemble models"""
        checkpoint = torch.load(path, map_location=self.device)
        
        for name, state_dict in checkpoint['models'].items():
            self.models[name].load_state_dict(state_dict)
        
        self.scaler = checkpoint['scaler']
        self.is_trained = True
        
        logger.info(f"Ensemble loaded from {path}")


def main():
    """Test deep learning models"""
    print("="*80)
    print("  PRODUCTION DEEP LEARNING MODEL TEST")
    print("="*80)
    
    # Create dummy data
    input_size = 100
    sequence_length = 60
    n_samples = 1000
    
    X = np.random.randn(n_samples, input_size)
    y = np.random.randn(n_samples)
    
    # Split
    split = int(0.8 * n_samples)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]
    
    # Initialize ensemble
    ensemble = EnsembleDeepLearningModel(input_size, sequence_length)
    
    # Train
    results = ensemble.train(
        X_train, y_train,
        X_val, y_val,
        epochs=5,  # Quick test
        batch_size=32
    )
    
    # Predict
    predictions = ensemble.predict(X_val)
    print(f"\nPredictions shape: {predictions.shape}")
    print(f"Sample predictions: {predictions[:5]}")
    
    print("\n✅ Test complete!")


if __name__ == '__main__':
    main()

