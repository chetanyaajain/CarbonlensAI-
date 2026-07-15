import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function CompanyPage({ params }: { params: { slug: string } }) {
  const companyName = params.slug
    .split("-")
    .map((part) => part[0]?.toUpperCase() + part.slice(1))
    .join(" ");

  return (
    <main className="workspace compact-page">
      <Link className="ghost-button compact-link" href="/">
        <ArrowLeft size={17} />
        Dashboard
      </Link>
      <section className="audit-band">
        <div className="audit-copy">
          <span className="eyebrow">Company workspace</span>
          <h1>{companyName}</h1>
          <p>This route is ready for persisted company audits from the FastAPI service.</p>
        </div>
      </section>
    </main>
  );
}

