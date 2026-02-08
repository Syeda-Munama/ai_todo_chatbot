import React from 'react';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
  description?: string;
  role?: string;
}

const CardRoot: React.FC<CardProps> = ({
  children,
  className = '',
  title,
  description,
  role = 'region',
  ...props
}) => {
  return (
    <div
      role={role}
      className={`rounded-xl bg-gray-900/50 backdrop-blur-sm border border-gray-800 shadow-xl ${className}`}
      {...props}
    >
      {(title || description) && (
        <div className="p-6 pb-0">
          {title && (
            <h3 className="text-2xl font-semibold tracking-tight text-white">
              {title}
            </h3>
          )}
          {description && (
            <p className="text-sm text-gray-400 mt-2">
              {description}
            </p>
          )}
        </div>
      )}
      <div className={title || description ? "p-6 pt-4" : "p-6"}>
        {children}
      </div>
    </div>
  );
};

interface CardHeaderProps {
  children: React.ReactNode;
  className?: string;
}

const CardHeader: React.FC<CardHeaderProps> = ({
  children,
  className = '',
}) => {
  return (
    <div className={`flex flex-col space-y-1.5 p-6 ${className}`} role="heading" aria-level={3}>
      {children}
    </div>
  );
};

interface CardTitleProps {
  children: React.ReactNode;
  className?: string;
}

const CardTitle: React.FC<CardTitleProps> = ({
  children,
  className = '',
}) => {
  return (
    <h3 className={`text-2xl font-semibold leading-none tracking-tight text-white ${className}`}>
      {children}
    </h3>
  );
};

interface CardDescriptionProps {
  children: React.ReactNode;
  className?: string;
}

const CardDescription: React.FC<CardDescriptionProps> = ({
  children,
  className = '',
}) => {
  return (
    <p className={`text-sm text-gray-400 ${className}`}>
      {children}
    </p>
  );
};

interface CardContentProps {
  children: React.ReactNode;
  className?: string;
}

const CardContent: React.FC<CardContentProps> = ({
  children,
  className = '',
}) => {
  return <div className={`p-6 pt-0 ${className}`}>{children}</div>;
};

interface CardFooterProps {
  children: React.ReactNode;
  className?: string;
}

const CardFooter: React.FC<CardFooterProps> = ({
  children,
  className = '',
}) => {
  return <div className={`flex items-center p-6 pt-0 ${className}`}>{children}</div>;
};

const Card = CardRoot as typeof CardRoot & {
  Header: typeof CardHeader;
  Title: typeof CardTitle;
  Description: typeof CardDescription;
  Content: typeof CardContent;
  Footer: typeof CardFooter;
};

Card.Header = CardHeader;
Card.Title = CardTitle;
Card.Description = CardDescription;
Card.Content = CardContent;
Card.Footer = CardFooter;

export default Card;
