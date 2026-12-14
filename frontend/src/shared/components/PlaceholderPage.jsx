import Button from './ui/Button.jsx'
import PageHeader from './ui/PageHeader.jsx'

export default function PlaceholderPage({
  title,
  description,
}) {
  return (
    <section>
      <PageHeader
        title={title}
        description={description}
      />

      <Button variant="secondary">
        این بخش در حال توسعه است
      </Button>
    </section>
  )
}