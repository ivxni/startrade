import styles from "./GlowButton.module.scss";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { ButtonBackground } from "./ButtonBackground";
export default function Button({ label, onClick, disabled, icon }) {

    return (
        <ButtonBackground>
            <button className={styles.GlowButton} onClick={onClick} disabled={disabled}>
                {label}
                <FontAwesomeIcon className={styles.GlowButton__icon} icon={icon} />
            </button>
        </ButtonBackground>
    );
}
