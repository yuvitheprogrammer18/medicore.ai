import { EmptyState, PageHeader } from '../components/StateViews'

export default function ComingSoon({ title }: { title: string }) {
  return (
    <>
      <PageHeader title={title} />
      <EmptyState title={`${title} is coming soon`} hint="This screen is planned for a later day in the build plan." />
    </>
  )
}
