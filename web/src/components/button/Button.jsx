import styles from "./Button.module.scss";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";

export default function Button({ variant, label, onClick, disabled, icon }) {
  let buttonClass = "";

  if (variant === "primary") {
    buttonClass = styles.Primary;
  } else if (variant === "secondary") {
    buttonClass = styles.Secondary;
  }

  return (
    <button className={buttonClass} onClick={onClick} disabled={disabled}>
      <FontAwesomeIcon icon={icon} />
      {label}
    </button>
  );
}
