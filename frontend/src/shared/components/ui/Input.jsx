import { useId } from 'react'

export default function Input({
  id,
  label,
  error,
  className = '',
  ...inputProps
}) {
  const generatedId = useId()
  const inputId = id || generatedId
  const errorId = `${inputId}-error`

  return (
    <div className="ui-form-field">
      {label && (
        <label htmlFor={inputId} className="ui-label">
          {label}
        </label>
      )}

      <input
        id={inputId}
        className={`ui-input ${className}`.trim()}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? errorId : undefined}
        {...inputProps}
      />

      {error && (
        <p id={errorId} className="ui-input-error" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}