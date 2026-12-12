export default function PageHeader({
  title,
  description,
  actions,
}) {
  return (
    <header className="ui-page-header">
      <div className="ui-page-header__content">
        <h1>{title}</h1>

        {description && <p>{description}</p>}
      </div>

      {actions && (
        <div className="ui-page-header__actions">
          {actions}
        </div>
      )}
    </header>
  )
}