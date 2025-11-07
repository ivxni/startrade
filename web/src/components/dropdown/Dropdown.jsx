import { useState, useRef, useEffect } from 'react';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faChevronDown } from '@fortawesome/free-solid-svg-icons';
import styles from './DropdownNew.module.scss';

const DropdownNew = ({ 
    label, 
    value, 
    onChange, 
    options = [], 
    placeholder = "Select an option",
    required = false 
}) => {
    const [isOpen, setIsOpen] = useState(false);
    const dropdownRef = useRef(null);

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
                setIsOpen(false);
            }
        };

        if (isOpen) {
            document.addEventListener('mousedown', handleClickOutside);
        }

        return () => {
            document.removeEventListener('mousedown', handleClickOutside);
        };
    }, [isOpen]);

    const handleSelect = (option) => {
        onChange({ target: { value: option } });
        setIsOpen(false);
    };

    const toggleDropdown = () => {
        setIsOpen(!isOpen);
    };

    return (
        <div className={styles.dropdown} ref={dropdownRef}>
            {label && (
                <label className={styles.dropdown__label}>
                    {label} {required && <span className={styles.dropdown__required}>*</span>}
                </label>
            )}
            
            <div className={styles.dropdown__wrapper}>
                <button
                    type="button"
                    className={`${styles.dropdown__trigger} ${isOpen ? styles.dropdown__trigger_open : ''}`}
                    onClick={toggleDropdown}
                >
                    <span className={value ? styles.dropdown__value : styles.dropdown__placeholder}>
                        {value || placeholder}
                    </span>
                    <FontAwesomeIcon 
                        icon={faChevronDown} 
                        className={`${styles.dropdown__icon} ${isOpen ? styles.dropdown__icon_open : ''}`}
                    />
                </button>
                
                {isOpen && (
                    <div className={styles.dropdown__menu}>
                        {options.length === 0 ? (
                            <div className={styles.dropdown__empty}>No options available</div>
                        ) : (
                            options.map((option, index) => (
                                <div
                                    key={index}
                                    className={`${styles.dropdown__option} ${value === option ? styles.dropdown__option_selected : ''}`}
                                    onClick={() => handleSelect(option)}
                                >
                                    {option}
                                </div>
                            ))
                        )}
                    </div>
                )}
            </div>
        </div>
    );
};

export default DropdownNew;

