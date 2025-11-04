import { useState } from 'react';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faChevronDown } from '@fortawesome/free-solid-svg-icons';
import styles from './Dropdown.module.scss';

const Dropdown = ({ 
    label, 
    value, 
    onChange, 
    options = [], 
    placeholder = "Select an option",
    required = false 
}) => {
    const [isOpen, setIsOpen] = useState(false);
    const [isHovered, setIsHovered] = useState(false);

    const handleSelect = (option) => {
        onChange({ target: { value: option } });
        setIsOpen(false);
    };

    const toggleDropdown = () => {
        setIsOpen(!isOpen);
    };

    return (
        <div className={styles.Dropdown}>
            {label && <label className={styles.Dropdown__label}>{label} {required && '*'}</label>}
            <div 
                className={`${styles.Dropdown__container} ${isOpen ? styles.Dropdown__container__open : ''}`}
                onMouseEnter={() => setIsHovered(true)}
                onMouseLeave={() => setIsHovered(false)}
            >
                <button
                    type="button"
                    className={styles.Dropdown__button}
                    onClick={toggleDropdown}
                >
                    <span className={value ? styles.Dropdown__button__value : styles.Dropdown__button__placeholder}>
                        {value || placeholder}
                    </span>
                    <FontAwesomeIcon 
                        icon={faChevronDown} 
                        className={`${styles.Dropdown__icon} ${isOpen ? styles.Dropdown__icon__open : ''} ${isHovered ? styles.Dropdown__icon__hovered : ''}`}
                    />
                </button>
                
                {isOpen && (
                    <>
                        <div className={styles.Dropdown__overlay} onClick={() => setIsOpen(false)} />
                        <div className={styles.Dropdown__menu}>
                            {options.map((option, index) => (
                                <div
                                    key={index}
                                    className={`${styles.Dropdown__option} ${value === option ? styles.Dropdown__option__selected : ''}`}
                                    onClick={() => handleSelect(option)}
                                >
                                    {option}
                                </div>
                            ))}
                        </div>
                    </>
                )}
            </div>
        </div>
    );
};

export default Dropdown;

