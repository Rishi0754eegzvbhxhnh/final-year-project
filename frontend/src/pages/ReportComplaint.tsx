import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { MapPin, Send, AlertCircle, Loader2 } from "lucide-react";
import { useMutation } from "@tanstack/react-query";
import { toast } from "sonner";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { api } from "@/lib/api";

interface ReportData {
  lat: number;
  lon: number;
  operator?: string;
  note: string;
}

export default function ReportComplaint() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState<ReportData>({
    lat: 0,
    lon: 0,
    operator: "",
    note: "",
  });
  const [useCurrentLocation, setUseCurrentLocation] = useState(false);
  const [locationError, setLocationError] = useState<string | null>(null);

  const reportMutation = useMutation({
    mutationFn: async (data: ReportData) => {
      const response = await api.post("/api/complaints", data);
      return response.data;
    },
    onSuccess: (data) => {
      toast.success("Complaint submitted successfully", {
        description: `Reference: ${data.ref_code}. Engineers have been notified.`,
      });
      navigate(`/app/complaints/${data.id}`);
    },
    onError: (error: any) => {
      toast.error("Failed to submit complaint", {
        description: error.response?.data?.detail || "Please try again",
      });
    },
  });

  const getCurrentLocation = () => {
    setUseCurrentLocation(true);
    setLocationError(null);

    if (!navigator.geolocation) {
      setLocationError("Geolocation is not supported by your browser");
      setUseCurrentLocation(false);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setFormData({
          ...formData,
          lat: position.coords.latitude,
          lon: position.coords.longitude,
        });
        setUseCurrentLocation(false);
        toast.success("Location captured", {
          description: `${position.coords.latitude.toFixed(6)}, ${position.coords.longitude.toFixed(6)}`,
        });
      },
      (error) => {
        setLocationError(error.message);
        setUseCurrentLocation(false);
        toast.error("Failed to get location", {
          description: error.message,
        });
      }
    );
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.lat || !formData.lon) {
      toast.error("Location required", {
        description: "Please provide a location or use your current location",
      });
      return;
    }

    if (!formData.note.trim() || formData.note.length < 10) {
      toast.error("Description required", {
        description: "Please describe the issue (at least 10 characters)",
      });
      return;
    }

    reportMutation.mutate(formData);
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Report a Problem</h1>
        <p className="text-muted-foreground mt-2">
          Submit a manual complaint about network issues. Engineers and admins will be notified immediately.
        </p>
      </div>

      <Alert>
        <AlertCircle className="h-4 w-4" />
        <AlertDescription>
          Your complaint will be sent to network engineers and administrators for investigation.
          You'll be notified of any updates via the platform.
        </AlertDescription>
      </Alert>

      <Card>
        <CardHeader>
          <CardTitle>Complaint Details</CardTitle>
          <CardDescription>
            Provide information about the network issue you're experiencing
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Location Section */}
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <Label className="text-base font-semibold">Location</Label>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={getCurrentLocation}
                  disabled={useCurrentLocation}
                >
                  {useCurrentLocation ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Getting location...
                    </>
                  ) : (
                    <>
                      <MapPin className="mr-2 h-4 w-4" />
                      Use Current Location
                    </>
                  )}
                </Button>
              </div>

              {locationError && (
                <Alert variant="destructive">
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>{locationError}</AlertDescription>
                </Alert>
              )}

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="lat">Latitude</Label>
                  <Input
                    id="lat"
                    type="number"
                    step="0.000001"
                    placeholder="13.0827"
                    value={formData.lat || ""}
                    onChange={(e) =>
                      setFormData({ ...formData, lat: parseFloat(e.target.value) || 0 })
                    }
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="lon">Longitude</Label>
                  <Input
                    id="lon"
                    type="number"
                    step="0.000001"
                    placeholder="80.2707"
                    value={formData.lon || ""}
                    onChange={(e) =>
                      setFormData({ ...formData, lon: parseFloat(e.target.value) || 0 })
                    }
                    required
                  />
                </div>
              </div>

              {formData.lat && formData.lon && (
                <p className="text-sm text-muted-foreground">
                  Location: {formData.lat.toFixed(6)}, {formData.lon.toFixed(6)}
                </p>
              )}
            </div>

            {/* Operator */}
            <div className="space-y-2">
              <Label htmlFor="operator">Network Operator (Optional)</Label>
              <Select
                value={formData.operator}
                onValueChange={(value) => setFormData({ ...formData, operator: value })}
              >
                <SelectTrigger id="operator">
                  <SelectValue placeholder="Auto-detect from location" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Airtel">Airtel</SelectItem>
                  <SelectItem value="Jio">Jio</SelectItem>
                  <SelectItem value="VI">VI (Vodafone Idea)</SelectItem>
                  <SelectItem value="BSNL">BSNL</SelectItem>
                  <SelectItem value="Other">Other</SelectItem>
                </SelectContent>
              </Select>
              <p className="text-sm text-muted-foreground">
                Leave empty to auto-detect based on nearby readings
              </p>
            </div>

            {/* Description */}
            <div className="space-y-2">
              <Label htmlFor="note">Problem Description *</Label>
              <Textarea
                id="note"
                placeholder="Describe the network issue you're experiencing... (minimum 10 characters)"
                value={formData.note}
                onChange={(e) => setFormData({ ...formData, note: e.target.value })}
                rows={6}
                required
                minLength={10}
                maxLength={2000}
              />
              <p className="text-sm text-muted-foreground">
                {formData.note.length} / 2000 characters
                {formData.note.length < 10 && formData.note.length > 0 && (
                  <span className="text-destructive"> (minimum 10 required)</span>
                )}
              </p>
            </div>

            {/* Submit */}
            <div className="flex gap-3">
              <Button
                type="submit"
                disabled={reportMutation.isPending}
                className="flex-1"
              >
                {reportMutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Submitting...
                  </>
                ) : (
                  <>
                    <Send className="mr-2 h-4 w-4" />
                    Submit Complaint
                  </>
                )}
              </Button>
              <Button
                type="button"
                variant="outline"
                onClick={() => navigate("/app/complaints")}
                disabled={reportMutation.isPending}
              >
                Cancel
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>What Happens Next?</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold text-sm">
              1
            </div>
            <div>
              <p className="font-medium">Immediate Notification</p>
              <p className="text-sm text-muted-foreground">
                Engineers and administrators receive instant email and Telegram alerts
              </p>
            </div>
          </div>
          <div className="flex gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold text-sm">
              2
            </div>
            <div>
              <p className="font-medium">Evidence Collection</p>
              <p className="text-sm text-muted-foreground">
                System automatically attaches nearby readings and signal data
              </p>
            </div>
          </div>
          <div className="flex gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold text-sm">
              3
            </div>
            <div>
              <p className="font-medium">Investigation</p>
              <p className="text-sm text-muted-foreground">
                Engineers review the complaint and update the status
              </p>
            </div>
          </div>
          <div className="flex gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold text-sm">
              4
            </div>
            <div>
              <p className="font-medium">Resolution & Verification</p>
              <p className="text-sm text-muted-foreground">
                You'll be notified when the issue is resolved and can verify the fix
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
