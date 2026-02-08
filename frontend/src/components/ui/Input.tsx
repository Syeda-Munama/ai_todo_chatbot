import React, { InputHTMLAttributes } from 'react';

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helperText?: string;
  fullWidth?: boolean;
  icon?: React.ReactNode;
}

const Input: React.FC<InputProps> = ({
  label,
  error,
  helperText,
  fullWidth = false,
  icon,
  className = '',
  id,
  ...props
}) => {
  // Generate a unique ID if none is provided
  const inputId = id || React.useId();

  const containerClasses = `space-y-2 ${fullWidth ? 'w-full' : ''}`;
  const inputBaseClasses = `
    flex h-11 w-full rounded-lg border-2
    px-4 py-2.5 text-base
    bg-gray-800/50
    placeholder:text-gray-500 text-gray-100
    focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500
    disabled:cursor-not-allowed disabled:opacity-50
    transition-all duration-200
    ${icon ? 'pl-12' : 'pl-4'}
  `;
  const inputVariantClasses = error
    ? 'border-red-500/50 focus:border-red-500 focus:ring-red-500/20'
    : 'border-gray-700';

  const inputClasses = `${inputBaseClasses} ${inputVariantClasses} ${className}`.trim();

  return (
    <div className={containerClasses}>
      {label && (
        <label
          htmlFor={inputId}
          className="text-sm font-semibold text-gray-300 flex items-center gap-2"
        >
          {icon && <span className="text-blue-500">{icon}</span>}
          {label}
        </label>
      )}
      <div className="relative">
        {icon && !label && (
          <div className="absolute left-4 top-1/2 -translate-y-1/2 text-blue-500">
            {icon}
          </div>
        )}
        <input
          id={inputId}
          className={inputClasses}
          aria-invalid={!!error}
          aria-describedby={error || helperText ? `${inputId}-description` : undefined}
          {...props}
        />
      </div>
      {(helperText || error) && (
        <p
          id={`${inputId}-description`}
          className={`text-sm flex items-center gap-1 ${error ? 'text-red-400 font-medium' : 'text-gray-500'}`}
        >
          {error && (
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
          )}
          {error || helperText}
        </p>
      )}
    </div>
  );
};

export default Input;
