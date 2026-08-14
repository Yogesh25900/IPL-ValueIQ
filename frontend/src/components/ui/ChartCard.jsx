import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "./Card";

export function ChartCard({ title, description, action, children, className }) {
  return (
    <Card hover className={className}>
      <CardHeader>
        <div>
          <CardTitle>{title}</CardTitle>
          {description && <CardDescription>{description}</CardDescription>}
        </div>
        {action}
      </CardHeader>
      <CardContent className="pt-2">{children}</CardContent>
    </Card>
  );
}
